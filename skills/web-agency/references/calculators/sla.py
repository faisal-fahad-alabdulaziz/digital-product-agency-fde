"""SLA / on-time performance.

Usage: python3 sla.py FILE --promised promised_at --actual delivered_at [--grace-min 0] [--group shift] [--filter col=value] [--out rows.csv]
On time = actual <= promised + grace. Rows missing either time go to review and are
excluded from the denominator (and reported), never assumed on time or late.
"""
import argparse
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from ops_lib import read_table, require_columns, parse_dt, percentile, pct, emit
from datetime import timedelta

ap = argparse.ArgumentParser()
ap.add_argument("file"); ap.add_argument("--sheet")
ap.add_argument("--promised", required=True); ap.add_argument("--actual", required=True)
ap.add_argument("--grace-min", type=float, default=0.0); ap.add_argument("--group")
ap.add_argument("--filter", action="append", default=[]); ap.add_argument("--out")
a = ap.parse_args()
rows = read_table(a.file, a.sheet)
require_columns(rows, [a.promised, a.actual] + ([a.group] if a.group else []) + [f.split("=")[0] for f in a.filter])
for f in a.filter:
    k, v = f.split("=", 1); rows = [r for r in rows if str(r.get(k, "")).strip() == v]
grace = timedelta(minutes=a.grace_min)
out, groups = [], {}
def g(key):
    return groups.setdefault(key, {"eligible": 0, "on_time": 0, "late": 0, "review": 0, "late_minutes": []})
for r in rows:
    p, act = parse_dt(r.get(a.promised)), parse_dt(r.get(a.actual))
    key = str(r.get(a.group, "")) if a.group else "all"
    if p is None or act is None:
        g(key)["review"] += 1; out.append({**r, "status": "review", "reason": "missing or unreadable time"}); continue
    late_min = (act - (p + grace)).total_seconds() / 60
    s = g(key); s["eligible"] += 1
    if late_min <= 0:
        s["on_time"] += 1; out.append({**r, "status": "on_time", "late_minutes": 0})
    else:
        s["late"] += 1; s["late_minutes"].append(late_min); out.append({**r, "status": "late", "late_minutes": round(late_min, 1)})
def fin(s):
    lm = s.pop("late_minutes")
    s["on_time_pct"] = pct(s["on_time"], s["eligible"])
    s["late_minutes_p50"] = None if not lm else round(percentile(lm, 50), 1)
    s["late_minutes_p90"] = None if not lm else round(percentile(lm, 90), 1)
    return s
tot = {"eligible": 0, "on_time": 0, "late": 0, "review": 0, "late_minutes": []}
for s in groups.values():
    for k in ("eligible", "on_time", "late", "review"): tot[k] += s[k]
    tot["late_minutes"] += s["late_minutes"]
summary = {"definition": f"on time = {a.actual} <= {a.promised} + {a.grace_min} min; denominator = rows with both times",
           "filters": a.filter, "total": fin(tot),
           "by_group": {k: fin(v) for k, v in sorted(groups.items())} if a.group else None,
           "percentile_method": "linear (Excel PERCENTILE.INC)"}
emit(summary, out, a.out)
