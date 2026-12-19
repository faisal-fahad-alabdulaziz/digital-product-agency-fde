"""Rule-based late-order root-cause classification (deterministic).

Usage: python3 late_root_cause.py FILE --config configs/late_rules.example.json [--out rows.csv]
Rules run in order; the first rule that matches decides. A row whose required value
is missing goes to "Needs review" - never guessed. See configs/late_rules.example.json.
Rule types:
  time_window      {"col","start","end","label","end_inclusive":false}  start inclusive, end exclusive by default; overnight allowed
  field_equals     {"col","values":[...],"label"}
  percentile_split {"col","p","method","population":"remaining|all_filtered","above","at_or_below"}
"""
import argparse
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from ops_lib import read_table, require_columns, parse_dt, parse_clock, to_num, blank, percentile, pct, emit, load_config

ap = argparse.ArgumentParser()
ap.add_argument("file"); ap.add_argument("--sheet"); ap.add_argument("--config", required=True); ap.add_argument("--out")
a = ap.parse_args()
cfg = load_config(a.config)
rows = read_table(a.file, a.sheet)
filt = cfg.get("filter", {})
need = list(filt) + [r["col"] for r in cfg["rules"]] + ([cfg["id_col"]] if cfg.get("id_col") else [])
require_columns(rows, need)
total_rows = len(rows)
rows = [r for r in rows if all(str(r.get(k, "")).strip() == str(v) for k, v in filt.items())]
REVIEW = cfg.get("review_label", "Needs review")
assigned = [None] * len(rows); reason = [""] * len(rows)
thresholds = {}
for rule in cfg["rules"]:
    t = rule["type"]; col = rule["col"]
    open_idx = [i for i in range(len(rows)) if assigned[i] is None]
    if t == "time_window":
        st, en = parse_clock(rule["start"]), parse_clock(rule["end"])
        for i in open_idx:
            dt = parse_dt(rows[i].get(col))
            if dt is None:
                assigned[i], reason[i] = REVIEW, f"missing or unreadable {col}"
            elif (lambda t, inc: (t >= st or (t <= en if inc else t < en)) if st > en else (st <= t and (t <= en if inc else t < en)))(dt.time(), rule.get("end_inclusive", False)):
                assigned[i], reason[i] = rule["label"], f"{col} {dt.time()} in {rule['start']}-{rule['end']}"
    elif t == "field_equals":
        vals = {str(v) for v in rule["values"]}
        for i in open_idx:
            if str(rows[i].get(col, "")).strip() in vals:
                assigned[i], reason[i] = rule["label"], f"{col} = {rows[i].get(col)}"
    elif t == "percentile_split":
        pop = open_idx if rule.get("population", "remaining") == "remaining" else list(range(len(rows)))
        vals = [to_num(rows[i].get(col)) for i in pop]
        vals = [v for v in vals if v is not None]
        thr = percentile(vals, rule["p"], rule.get("method", "linear"))
        thresholds[rule.get("name", col)] = {"p": rule["p"], "method": rule.get("method", "linear"),
                                            "population": rule.get("population", "remaining"), "n": len(vals), "threshold": thr}
        for i in open_idx:
            v = to_num(rows[i].get(col))
            if v is None or thr is None:
                assigned[i], reason[i] = REVIEW, f"missing {col}" if v is None else "threshold not computable"
            elif v > thr:
                assigned[i], reason[i] = rule["above"], f"{col} {v:g} > P{rule['p']} {thr:g}"
            else:
                assigned[i], reason[i] = rule["at_or_below"], f"{col} {v:g} <= P{rule['p']} {thr:g}"
    else:
        raise SystemExit(f"unknown rule type {t}")
for i in range(len(rows)):
    if assigned[i] is None:
        assigned[i], reason[i] = cfg.get("unmatched_label", REVIEW), "no rule matched"
labels = [r.get("label") for r in cfg["rules"] if r.get("label")] + \
         [x for r in cfg["rules"] for x in (r.get("above"), r.get("at_or_below")) if x]
counts = {l: assigned.count(l) for l in dict.fromkeys(labels + [REVIEW])}
n = len(rows)
dates = sorted(d for d in (parse_dt(r.get(cfg["rules"][0]["col"])) for r in rows) if d)
summary = {"rows_in_file": total_rows, "boundaries": "time windows: start inclusive, end exclusive unless end_inclusive=true; percentile population default = rows not yet classified", "rows_after_filter": n, "filter": filt,
           "counts": counts, "percent_of_filtered": {k: pct(v, n) for k, v in counts.items()},
           "thresholds": thresholds,
           "date_range": [str(dates[0].date()), str(dates[-1].date())] if dates else None,
           "distinct_days": len({d.date() for d in dates}) if dates else 0,
           "check": "sum of counts == rows_after_filter: " + str(sum(counts.values()) == n)}
idc = cfg.get("id_col")
out = [{**rows[i], "root_cause": assigned[i], "rule_reason": reason[i]} for i in range(n)]
emit(summary, out, a.out)
