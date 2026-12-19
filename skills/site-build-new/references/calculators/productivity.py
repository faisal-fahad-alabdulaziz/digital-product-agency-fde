"""Productivity: units per hour (UPH), tasks per hour (TPH), etc.

Usage: python3 productivity.py FILE --units units --hours productive_hours [--group shift] [--target 160] [--out rows.csv]
Rate = SUM(units) / SUM(hours) per group (never the average of individual rates).
Rows with missing/zero/negative hours or missing units go to review.
"""
import argparse
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from ops_lib import read_table, require_columns, to_num, pct, emit

ap = argparse.ArgumentParser()
ap.add_argument("file"); ap.add_argument("--sheet")
ap.add_argument("--units", required=True); ap.add_argument("--hours", required=True)
ap.add_argument("--group"); ap.add_argument("--target", type=float); ap.add_argument("--label", default="UPH")
ap.add_argument("--out")
a = ap.parse_args()
rows = read_table(a.file, a.sheet)
require_columns(rows, [a.units, a.hours] + ([a.group] if a.group else []))
G, out = {}, []
for r in rows:
    u, h = to_num(r.get(a.units)), to_num(r.get(a.hours))
    key = str(r.get(a.group, "")) if a.group else "all"
    s = G.setdefault(key, {"units": 0.0, "hours": 0.0, "rows": 0, "review": 0})
    if u is None or h is None or h <= 0 or u < 0:
        s["review"] += 1; out.append({**r, "status": "review", "reason": "missing/invalid units or hours"}); continue
    s["units"] += u; s["hours"] += h; s["rows"] += 1
    out.append({**r, "status": "ok", a.label: round(u / h, 2)})
def fin(s):
    s[a.label] = round(s["units"] / s["hours"], 2) if s["hours"] else None
    if a.target and s[a.label] is not None:
        s["vs_target_pct"] = pct(s[a.label], a.target)
    return s
tot = {"units": sum(s["units"] for s in G.values()), "hours": sum(s["hours"] for s in G.values()),
       "rows": sum(s["rows"] for s in G.values()), "review": sum(s["review"] for s in G.values())}
summary = {"definition": f"{a.label} = SUM({a.units}) / SUM({a.hours})", "target": a.target,
           "total": fin(tot), "by_group": {k: fin(v) for k, v in G.items()} if a.group else None,
           "note": "Groups are shown side by side, not ranked."}
emit(summary, out, a.out)
