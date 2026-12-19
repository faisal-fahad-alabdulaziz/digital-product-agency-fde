"""Labour plan by hour: heads required vs heads rostered.

Usage: python3 labor_plan.py FILE --period hour --forecast forecast_units --rostered rostered_heads
       --rate 160 [--allowance-pct 15] [--out rows.csv]
required = ceil(forecast / (rate x (1 - allowance))). gap = rostered - required (negative = short).
Rate and allowance are the site's choice; change them freely and record the change.
"""
import argparse, math
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from ops_lib import read_table, require_columns, to_num, emit

ap = argparse.ArgumentParser()
ap.add_argument("file"); ap.add_argument("--sheet")
ap.add_argument("--period", required=True); ap.add_argument("--forecast", required=True); ap.add_argument("--rostered")
ap.add_argument("--rate", type=float, required=True); ap.add_argument("--allowance-pct", type=float, default=0.0)
ap.add_argument("--out")
a = ap.parse_args()
rows = read_table(a.file, a.sheet)
require_columns(rows, [a.period, a.forecast] + ([a.rostered] if a.rostered else []))
eff = a.rate * (1 - a.allowance_pct / 100.0)
if eff <= 0: raise SystemExit("rate x (1 - allowance) must be positive")
out, short_periods, short_heads, review = [], 0, 0, 0
for r in rows:
    f = to_num(r.get(a.forecast)); ro = to_num(r.get(a.rostered)) if a.rostered else None
    if f is None or f < 0:
        review += 1; out.append({**r, "status": "review", "reason": "missing/invalid forecast"}); continue
    req = math.ceil(round(f / eff, 9)) if f > 0 else 0
    gap = None if ro is None else ro - req
    if gap is not None and gap < 0: short_periods += 1; short_heads += -gap
    out.append({a.period: r.get(a.period), "forecast": f, "required_heads": req, "rostered_heads": ro, "gap": gap,
                "status": "short" if gap is not None and gap < 0 else ("ok" if gap is not None else "no roster")})
summary = {"definition": f"required = ceil(forecast / ({a.rate} x (1 - {a.allowance_pct}%)))", "effective_rate": round(eff, 3),
           "periods": len(out) - review, "review": review, "periods_short": short_periods, "head_hours_short": short_heads,
           "table": [o for o in out if o.get("status") != "review"]}
emit(summary, out, a.out)
