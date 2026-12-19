"""Pareto of categories (error types, root causes, process steps).

Usage: python3 pareto.py FILE --col error_type [--weight minutes_lost] [--out rows.csv]
Counts (or sums the weight) per category, sorted, with cumulative %. Blank categories are
reported as "(blank)" so they are visible, not dropped.
Use process steps, error types or causes - not person names - as the category.
"""
import argparse
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from ops_lib import read_table, require_columns, to_num, blank, emit

ap = argparse.ArgumentParser()
ap.add_argument("file"); ap.add_argument("--sheet"); ap.add_argument("--col", required=True)
ap.add_argument("--weight"); ap.add_argument("--out")
a = ap.parse_args()
rows = read_table(a.file, a.sheet)
require_columns(rows, [a.col] + ([a.weight] if a.weight else []))
T, bad = {}, 0
for r in rows:
    k = "(blank)" if blank(r.get(a.col)) else str(r.get(a.col)).strip()
    w = 1.0
    if a.weight:
        w = to_num(r.get(a.weight))
        if w is None: bad += 1; continue
    T[k] = T.get(k, 0.0) + w
total = sum(T.values()); cum = 0.0; table = []
for k, v in sorted(T.items(), key=lambda kv: (-kv[1], kv[0])):
    cum += v
    table.append({"category": k, "value": round(v, 3), "pct": round(100 * v / total, 1) if total else None,
                  "cumulative_pct": round(100 * cum / total, 1) if total else None})
vital = [t["category"] for t in table if t["cumulative_pct"] is not None and t["cumulative_pct"] - t["pct"] < 80]
summary = {"measure": f"SUM({a.weight})" if a.weight else "count of rows", "total": round(total, 3),
           "rows_skipped_bad_weight": bad, "table": table, "categories_to_80pct": vital}
emit(summary, table, a.out)
