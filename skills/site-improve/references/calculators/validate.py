"""Validate an operations export before any calculation.

Usage: python3 validate.py FILE --required a,b --unique id (or emp+date) --numeric qty,hours --datetime created_at --date work_date [--out rows.csv]
Each row becomes accepted / review (fixable: blanks, bad numbers/dates) / rejected (duplicate key).
"""
import argparse
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from ops_lib import read_table, require_columns, blank, to_num, parse_dt, parse_date, emit
from datetime import datetime

ap = argparse.ArgumentParser()
ap.add_argument("file"); ap.add_argument("--sheet")
ap.add_argument("--required", default=""); ap.add_argument("--unique", default="")
ap.add_argument("--numeric", default=""); ap.add_argument("--datetime", default=""); ap.add_argument("--date", default="")
ap.add_argument("--out")
a = ap.parse_args()
split = lambda s: [c.strip() for c in s.split(",") if c.strip()]
req, num, dts, dds = split(a.required), split(a.numeric), split(a.datetime), split(a.date)
ukey = [c.strip() for c in a.unique.split("+") if c.strip()]
rows = read_table(a.file, a.sheet)
require_columns(rows, req + num + dts + dds + ukey)
seen, out = {}, []
counts = {"accepted": 0, "review": 0, "rejected": 0}
reasons = {}
for i, r in enumerate(rows, start=2):
    why = []
    for c in req:
        if blank(r.get(c)): why.append(f"blank {c}")
    for c in num:
        if blank(r.get(c)): why.append(f"blank {c}") if c not in req else None
        elif to_num(r.get(c)) is None: why.append(f"not a number: {c}")
        elif to_num(r.get(c)) < 0: why.append(f"negative: {c}")
    for c in dts:
        if not blank(r.get(c)) and parse_dt(r.get(c)) is None: why.append(f"unreadable date/time: {c}")
    for c in dds:
        if not blank(r.get(c)) and parse_date(r.get(c)) is None: why.append(f"unreadable date: {c}")
    status = "review" if why else "accepted"
    if ukey:
        k = tuple(str(r.get(c, "")).strip() for c in ukey)
        if not any(blank(x) for x in k):
            if k in seen:
                status, why = "rejected", why + [f"duplicate {a.unique} (first at line {seen[k]})"]
            else:
                seen[k] = i
    counts[status] += 1
    for w in why: reasons[w.split(' (')[0]] = reasons.get(w.split(' (')[0], 0) + 1
    out.append({"line": i, **r, "status": status, "reasons": "; ".join(why)})
dates = sorted([d for d in (parse_dt(r.get(c)) for r in rows for c in dts) if d] +
               [datetime.combine(d, datetime.min.time()) for d in (parse_date(r.get(c)) for r in rows for c in dds) if d])
summary = {"file": a.file, "rows": len(rows), **counts, "issues": reasons,
           "date_range": [str(dates[0]), str(dates[-1])] if dates else None,
           "distinct_days": len({d.date() for d in dates}) if dates else None,
           "note": "Only accepted rows should feed KPIs. Review rows need a person; they are never guessed."}
emit(summary, out, a.out)
