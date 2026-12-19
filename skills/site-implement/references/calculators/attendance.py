"""Attendance, worked hours and overtime hours (no pay amounts).

Usage: python3 attendance.py FILE --employee emp_id --date date --in clock_in --out-col clock_out
       [--scheduled-start sched_start] [--config configs/attendance.example.json] [--out rows.csv]
Config: shift_hours (regular hours per day before overtime), break_minutes (unpaid, deducted),
        late_grace_minutes, ot_method: "worked_over_shift" (default: worked hours above shift_hours)
        or "after_scheduled_end" (only time after scheduled start + shift_hours + break; needs --scheduled-start).
        Duplicate employee/date rows: the first is counted, later ones go to review (reported). Overnight shifts: clock_out earlier than clock_in = next day.
Missing punch -> review (hours not counted). Pay rates and legal OT multipliers belong to HR/payroll rules.
"""
import argparse
from datetime import datetime, timedelta
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from ops_lib import read_table, require_columns, parse_date, parse_clock, parse_dt, blank, emit, load_config

ap = argparse.ArgumentParser()
ap.add_argument("file"); ap.add_argument("--sheet")
ap.add_argument("--employee", required=True); ap.add_argument("--date", required=True)
ap.add_argument("--in", dest="cin", required=True); ap.add_argument("--out-col", dest="cout", required=True)
ap.add_argument("--scheduled-start"); ap.add_argument("--config"); ap.add_argument("--out")
a = ap.parse_args()
cfg = load_config(a.config, {"shift_hours": 8, "break_minutes": 0, "late_grace_minutes": 0})
rows = read_table(a.file, a.sheet)
require_columns(rows, [a.employee, a.date, a.cin, a.cout] + ([a.scheduled_start] if a.scheduled_start else []))
E, out, seen = {}, [], set()
for r in rows:
    emp, d = str(r.get(a.employee, "")).strip(), parse_date(r.get(a.date))
    s = E.setdefault(emp, {"days_worked": 0, "hours": 0.0, "regular_hours": 0.0, "overtime_hours": 0.0,
                           "late_days": 0, "missing_punch": 0, "duplicates": 0})
    if not emp or d is None:
        s["missing_punch"] += 1; out.append({**r, "status": "review", "reason": "missing employee or date"}); continue
    if (emp, d) in seen:
        s["duplicates"] += 1; out.append({**r, "status": "review", "reason": "duplicate employee/date (first row counted)"}); continue
    seen.add((emp, d))
    ti, to = parse_clock(r.get(a.cin)), parse_clock(r.get(a.cout))
    if ti is None or to is None:
        s["missing_punch"] += 1; out.append({**r, "status": "review", "reason": "missing or unreadable punch"}); continue
    start = datetime.combine(d, ti); end = datetime.combine(d, to)
    if end <= start: end += timedelta(days=1)
    hrs = max(0.0, (end - start).total_seconds() / 3600 - cfg.get("break_minutes", 0) / 60)
    reg = min(hrs, cfg["shift_hours"]); ot = max(0.0, hrs - cfg["shift_hours"])
    late = None; sched = None
    if a.scheduled_start and not blank(r.get(a.scheduled_start)):
        ss = parse_clock(r.get(a.scheduled_start))
        if ss:
            sched = datetime.combine(d, ss)
            if (start - sched).total_seconds() > 12 * 3600: sched += timedelta(days=1)
            if (sched - start).total_seconds() > 12 * 3600: sched -= timedelta(days=1)
            late = round((start - sched).total_seconds() / 60, 1)
            if late > cfg.get("late_grace_minutes", 0): s["late_days"] += 1
    if cfg.get("ot_method", "worked_over_shift") == "after_scheduled_end":
        if sched is None:
            s["missing_punch"] += 1; out.append({**r, "status": "review", "reason": "no scheduled start for after_scheduled_end method"}); continue
        sched_end = sched + timedelta(hours=cfg["shift_hours"], minutes=cfg.get("break_minutes", 0))
        ot = max(0.0, (end - sched_end).total_seconds() / 3600); reg = max(0.0, hrs - ot)
    s["days_worked"] += 1; s["hours"] += hrs; s["regular_hours"] += reg; s["overtime_hours"] += ot
    out.append({**r, "status": "ok", "hours": round(hrs, 2), "regular": round(reg, 2), "overtime": round(ot, 2),
                "late_minutes": late})
for s in E.values():
    for k in ("hours", "regular_hours", "overtime_hours"): s[k] = round(s[k], 2)
tot = {k: round(sum(s[k] for s in E.values()), 2) for k in ("days_worked", "hours", "regular_hours", "overtime_hours", "late_days", "missing_punch", "duplicates")}
summary = {"config": cfg, "employees": len(E), "total": tot, "by_employee": E,
           "note": "Hours only. Pay, OT rate and legal limits come from HR/payroll rules. Review rows are not counted."}
emit(summary, out, a.out)
