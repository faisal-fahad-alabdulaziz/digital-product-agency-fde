"""General KPI engine: any operations KPI defined in a JSON config, computed deterministically.

Usage:
  python3 kpi_engine.py FILE --config my_kpis.json [--group shift] [--map "their col=standard_col,..."]
                        [--param name=value ...] [--out rows.csv]
  python3 kpi_engine.py FILE --library configs/kpi_library.json --section inventory [--kpis "a,b"] ...

Config schema (every part is editable by the user):
{
  "params":  {"hourly_rate_sar": 25, "putaway_target_h": 4},           # constants, overridable with --param
  "columns": {"Their Header": "standard_name"},                          # optional rename map
  "derived": [                                                           # new per-row fields
    {"name": "dock_to_stock_h", "type": "duration_hours",   "start": "received_at", "end": "putaway_at"},
    {"name": "late_min",        "type": "duration_minutes", "start": "promised_at", "end": "dispatched_at"},
    {"name": "loss_units",      "type": "expr", "expr": "max(0, expected - counted)"}
  ],
  "kpis": [
    {"name": "Shrinkage %", "unit": "%", "scale": 100,
     "numerator":   {"agg": "sum", "col": "loss_units"},
     "denominator": {"agg": "sum", "col": "expected"}},
    {"name": "Putaway within target %", "unit": "%", "scale": 100,
     "numerator":   {"agg": "count_if", "where": [["dock_to_stock_h", "<=", "$putaway_target_h"]]},
     "denominator": {"agg": "count", "where": [["dock_to_stock_h", "not_blank"]]}},
    {"name": "Dock-to-stock P90 (h)", "unit": "h", "value": {"agg": "p90", "col": "dock_to_stock_h"}}
  ]
}
Aggregations: count, count_if, sum, mean, median, p50, p90, p95, min, max, distinct, const (value or "$param").
Every aggregation accepts "where": [[col, op, value], ...] (all must hold).
Ops: == != > >= < <= in not_in blank not_blank ==col !=col >col <col  (value "$name" = param).
Expressions: + - * / ( ), numbers, column names, params, max() min() abs() round(); a blank input makes the row's value blank.
A row whose needed value is blank or unreadable is excluded from that KPI and counted in "excluded_rows".
Ratios use a paired population by default: a row is used only if all value columns of the numerator
and denominator are readable ("paired": false on a KPI turns this off).
A KPI whose columns do not exist in the file is reported as "not computable" with the missing columns.
"""
from __future__ import annotations

import argparse
import ast
import math
import operator
import sys

import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from ops_lib import (blank, emit, fail, load_config, parse_dt, pct, percentile,
                     read_table, to_num)

# ---------------------------------------------------------------- safe expressions
_BIN = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}
_FUN = {"max": max, "min": min, "abs": abs, "round": round}


def compile_expr(src: str):
    tree = ast.parse(src, mode="eval")
    names = set()
    for n in ast.walk(tree):
        if isinstance(n, (ast.Expression, ast.BinOp, ast.UnaryOp, ast.USub, ast.UAdd, ast.Load, ast.Constant)):
            continue
        if isinstance(n, tuple(_BIN)):
            continue
        if isinstance(n, ast.Name):
            if n.id not in _FUN:
                names.add(n.id)
            continue
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in _FUN:
            continue
        raise ValueError(f"not allowed in expression: {type(n).__name__} in {src!r}")
    return tree, names


def eval_expr(tree, env):
    def ev(n):
        if isinstance(n, ast.Expression):
            return ev(n.body)
        if isinstance(n, ast.Constant):
            return float(n.value)
        if isinstance(n, ast.Name):
            return env.get(n.id)
        if isinstance(n, ast.UnaryOp):
            v = ev(n.operand)
            return None if v is None else (-v if isinstance(n.op, ast.USub) else v)
        if isinstance(n, ast.BinOp):
            a, b = ev(n.left), ev(n.right)
            if a is None or b is None:
                return None
            if isinstance(n.op, ast.Div) and b == 0:
                return None
            return _BIN[type(n.op)](a, b)
        if isinstance(n, ast.Call):
            args = [ev(x) for x in n.args]
            if any(x is None for x in args):
                return None
            return float(_FUN[n.func.id](*args))
        raise ValueError("bad expression")
    return ev(tree)


# ---------------------------------------------------------------- helpers
def resolve(v, params):
    if isinstance(v, str) and v.startswith("$"):
        if v[1:] not in params:
            fail(f"unknown parameter {v}")
        return params[v[1:]]
    return v


def cell(row, col):
    v = row.get(col)
    n = to_num(v)
    if n is not None:
        return n
    d = parse_dt(v)
    if d is not None:
        return d
    return None if blank(v) else str(v).strip()


def cond_ok(row, cond, params):
    col, op = cond[0], cond[1]
    val = resolve(cond[2], params) if len(cond) > 2 else None
    x = cell(row, col)
    if op == "blank":
        return x is None
    if op == "not_blank":
        return x is not None
    if x is None:
        return None                       # unknown -> excluded
    if op in ("==col", "!=col", ">col", "<col"):
        y = cell(row, val)
        if y is None:
            return None
        return {"==col": x == y, "!=col": x != y, ">col": x > y, "<col": x < y}[op]
    if op in ("in", "not_in"):
        vals = {str(v) for v in val}
        s = str(row.get(col)).strip() if not isinstance(x, float) else (str(int(x)) if x.is_integer() else str(x))
        hit = s in vals or str(row.get(col)).strip() in vals
        return hit if op == "in" else not hit
    yn = to_num(val)
    if isinstance(x, float) and yn is not None:
        y = yn
    else:
        x, y = str(row.get(col)).strip(), str(val)
    try:
        return {"==": x == y, "!=": x != y, ">": x > y, ">=": x >= y, "<": x < y, "<=": x <= y}[op]
    except KeyError:
        fail(f"unknown operator {op}")
    except TypeError:
        return None


def cols_of(spec):
    out = set()
    if not spec:
        return out
    if spec.get("col"):
        out.add(spec["col"])
    for c in spec.get("where", []):
        out.add(c[0])
        if c[1] in ("==col", "!=col", ">col", "<col"):
            out.add(c[2])
    return out


def aggregate(rows, spec, params):
    """Return (value, excluded_count)."""
    agg = spec["agg"]
    if agg == "const":
        v = resolve(spec["value"], params)
        return to_num(v), 0
    excluded = 0
    sel = []
    for r in rows:
        ok = True
        for c in spec.get("where", []):
            res = cond_ok(r, c, params)
            if res is None:
                ok = None
                break
            if not res:
                ok = False
                break
        if ok is None:
            excluded += 1
            continue
        if ok or agg in ("count_if",):
            sel.append((r, ok))
    if agg == "count":
        return float(sum(1 for _, ok in sel if ok)), excluded
    if agg == "count_if":
        return float(sum(1 for _, ok in sel if ok)), excluded
    if agg == "distinct":
        vals = {str(r.get(spec["col"])).strip() for r, ok in sel if ok and not blank(r.get(spec["col"]))}
        return float(len(vals)), excluded
    nums = []
    for r, ok in sel:
        if not ok:
            continue
        v = to_num(r.get(spec["col"]))
        if v is None:
            excluded += 1
            continue
        nums.append(v)
    if agg == "sum":
        if not nums and excluded:
            return None, excluded           # nothing readable: not computable, not zero
        return float(sum(nums)), excluded
    if not nums:
        return None, excluded
    if agg == "mean":
        return sum(nums) / len(nums), excluded
    if agg in ("median", "p50"):
        return percentile(nums, 50), excluded
    if agg in ("p90", "p95"):
        return percentile(nums, int(agg[1:])), excluded
    if agg == "min":
        return min(nums), excluded
    if agg == "max":
        return max(nums), excluded
    fail(f"unknown aggregation {agg}")


def compute_kpi(rows, k, params):
    scale = float(resolve(k.get("scale", 1), params))
    if "value" in k:
        v, ex = aggregate(rows, k["value"], params)
        return (None if v is None else v * scale), {"value": v}, ex
    # Paired population: a row counts in a ratio only if every value column used by the
    # numerator and denominator is readable, so both sides describe the same rows.
    paired_ex = 0
    if k.get("paired", True):
        vcols = [s["col"] for s in (k["numerator"], k["denominator"])
                 if s.get("col") and s["agg"] not in ("count", "count_if", "distinct", "const")]
        if vcols:
            kept = [r for r in rows if all(to_num(r.get(c)) is not None for c in vcols)]
            paired_ex = len(rows) - len(kept)
            rows = kept
    n, ex1 = aggregate(rows, k["numerator"], params)
    d, ex2 = aggregate(rows, k["denominator"], params)
    val = None if (n is None or not d) else n / d * scale
    return val, {"numerator": n, "denominator": d}, paired_ex + max(ex1, ex2)


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--sheet")
    ap.add_argument("--config")
    ap.add_argument("--library")
    ap.add_argument("--section", help="library section, or 'all'")
    ap.add_argument("--kpis", help="comma-separated KPI names to keep")
    ap.add_argument("--group")
    ap.add_argument("--map", default="", help='"their col=standard,..."')
    ap.add_argument("--param", action="append", default=[])
    ap.add_argument("--decimals", type=int, default=2)
    ap.add_argument("--out")
    a = ap.parse_args()

    if a.library:
        lib = load_config(a.library)
        secs = [s for s in lib["sections"]] if a.section in (None, "all") else [a.section]
        cfg = {"params": dict(lib.get("params", {})), "derived": [], "kpis": []}
        for s in secs:
            if s not in lib["sections"]:
                fail(f"unknown section {s}; available: {list(lib['sections'])}")
            cfg["derived"] += lib["sections"][s].get("derived", [])
            cfg["kpis"] += lib["sections"][s]["kpis"]
        if a.config:
            extra = load_config(a.config)
            cfg["params"].update(extra.get("params", {}))
            cfg["columns"] = extra.get("columns", {})
    elif a.config:
        cfg = load_config(a.config)
    else:
        fail("give --config or --library")
    params = {k: (to_num(v) if to_num(v) is not None else v) for k, v in cfg.get("params", {}).items()}
    for p in a.param:
        k, v = p.split("=", 1)
        params[k.strip()] = to_num(v) if to_num(v) is not None else v.strip()
    if a.kpis:
        keep = {x.strip() for x in a.kpis.split(",")}
        cfg["kpis"] = [k for k in cfg["kpis"] if k["name"] in keep]

    rows = read_table(a.file, a.sheet)
    if not rows:
        fail("the file has no data rows")
    rename = dict(cfg.get("columns", {}))
    for pair in [x for x in a.map.split(",") if "=" in x]:
        k, v = pair.split("=", 1)
        rename[k.strip()] = v.strip()
    if rename:
        rows = [{rename.get(k, k): v for k, v in r.items()} for r in rows]
    have = set(rows[0].keys())

    # derived fields
    derived_ok = {}
    for d in cfg.get("derived", []):
        t = d["type"]
        if t in ("duration_hours", "duration_minutes"):
            need = {d["start"], d["end"]}
            div = 3600 if t == "duration_hours" else 60
            if not need <= have:
                derived_ok[d["name"]] = sorted(need - have)
                continue
            for r in rows:
                s, e = parse_dt(r.get(d["start"])), parse_dt(r.get(d["end"]))
                r[d["name"]] = "" if (s is None or e is None) else round((e - s).total_seconds() / div, 6)
        elif t == "expr":
            tree, names = compile_expr(d["expr"])
            missing = sorted(n for n in names if n not in have and n not in params and n not in derived_ok and n not in [x["name"] for x in cfg.get("derived", [])])
            if missing:
                derived_ok[d["name"]] = missing
                continue
            for r in rows:
                env = {n: (params[n] if n in params and n not in r else to_num(r.get(n))) for n in names}
                v = eval_expr(tree, env)
                r[d["name"]] = "" if v is None else round(v, 6)
        else:
            fail(f"unknown derived type {t}")
        have.add(d["name"])
    unavailable_derived = {k: v for k, v in derived_ok.items() if isinstance(v, list)}

    groups = {"all": rows}
    if a.group:
        if a.group not in have:
            fail(f"group column {a.group!r} not in file")
        groups = {}
        for r in rows:
            groups.setdefault(str(r.get(a.group, "")).strip() or "(blank)", []).append(r)

    results, not_computable = [], []
    for k in cfg["kpis"]:
        need = set()
        for part in ("numerator", "denominator", "value"):
            need |= cols_of(k.get(part))
        miss = sorted(c for c in need if c not in have)
        if miss:
            why = []
            for c in miss:
                why.append(f"{c} (derived; needs {unavailable_derived[c]})" if c in unavailable_derived else c)
            not_computable.append({"kpi": k["name"], "missing_columns": why})
            continue
        entry = {"kpi": k["name"], "unit": k.get("unit", ""), "definition": k.get("definition", "")}
        for g, grows in groups.items():
            val, parts, ex = compute_kpi(grows, k, params)
            entry_g = {"value": None if val is None else round(val, a.decimals),
                       **{p: (None if v is None else round(v, 4)) for p, v in parts.items()},
                       "rows": len(grows), "excluded_rows": ex}
            if a.group:
                entry.setdefault("by_group", {})[g] = entry_g
            else:
                entry.update(entry_g)
        results.append(entry)

    out_rows = rows if a.out else None
    summary = {"file": a.file, "rows": len(rows), "params": params, "group_by": a.group,
               "kpis": results, "not_computable": not_computable,
               "note": "Groups are shown side by side, not ranked. Excluded rows had a blank or unreadable value needed by that KPI."}
    emit(summary, out_rows, a.out)


if __name__ == "__main__":
    main()
