# Attendance, overtime and payroll preparation

1. **Config from the contract/HR rules:** regular hours per day, unpaid break, late grace, overnight shifts. Pay rates and legal overtime multipliers come from HR/payroll; `attendance.py` produces hours; SAR (overtime pay, premium, idle cost) comes from the KPI engine's `labour` section once the base rate and multiplier are given.
2. **Run `attendance.py`:** days worked, worked/regular/overtime hours, late days, missing punches, duplicates. Missing punches and duplicates go to review and are listed for correction, never filled in.
3. **Reconcile** totals with the roster and the previous month; flag unusual overtime by team/day for the manager to confirm.
4. **Payroll email/report:** a draft with totals and review items, the user's signature, sent only after the user approves.
5. Treat attendance data as personal data: IDs in working files, names only where the payroll recipient needs them.
