# Calculators guide

All calculators are in `references/calculators/` of the active skill. Run them with `python3 -I references/calculators/<name>.py …` (or by absolute path; isolated mode works). Each prints a JSON summary; `--out file.csv` writes row-level results with a status and reason. Python 3 standard library; `.xlsx` input needs `openpyxl`.

## Before any number
1. Copy the user's file into the working directory; never edit the original.
2. Read the header row and map the user's column names (`--map "Their Header=standard_col"` for the KPI engine, or the calculator's arguments).
3. `validate.py` first: `--required`, `--unique` (one column or `emp+date`), `--numeric`, `--datetime`, `--date`. Report rows, period, distinct days, accepted / review / rejected.
4. Load the domain playbook and, for any site with temperature zones, bins and totes, `ops/dark-store.md`.
5. KPI card with the exact command.

## Calculators
| Script | Computes | Notes |
|---|---|---|
| `kpi_engine.py` | **any KPI** from a JSON definition; with `--library configs/kpi_library.json --section …` the A–Z catalogue (`ops/kpi-catalog.md`): inbound, inventory, waste/expiry, orders/outbound (OTIF, fill rate, cycle time, cost per order), labour (UPH, utilisation, absenteeism, OT cost), returns, equipment, safety, space, customer | derived fields, safe formulas, filters, parameters (`--param`), group by (`--group`), paired rows for ratios; KPIs whose columns are missing are listed as not computable |
| `validate.py` | accepted / review / rejected rows, issues, period | duplicates rejected; blanks in required or numeric columns, bad numbers and unreadable dates to review |
| `sla.py` | on-time %, late counts, late-minute P50/P90 by group | missing time → review |
| `late_root_cause.py` | late-order root-cause counts by ordered rules | time windows start-inclusive, end-exclusive unless `end_inclusive`; percentile split with method and population; missing → review |
| `productivity.py` | UPH/TPH by group vs target | SUM/SUM |
| `attendance.py` | hours, regular, overtime, late days, missing punches | `ot_method`: `worked_over_shift` or `after_scheduled_end`; hours only |
| `labor_plan.py` | heads required vs rostered per hour | rate and allowance are the site's choice |
| `inventory_reconcile.py` | loss/gain/net, bridges, unbridged; challenges and approved changes | `--review-existing`, `--changes` with change log |
| `pareto.py` | Pareto by count or weight | blanks shown |

Example configs in `calculators/configs/` come from one dark store; build the user's own and record changes (`ops/change-control.md`).
Percentile methods: `linear` (= Excel PERCENTILE.INC, default), `exclusive` (= PERCENTILE.EXC), `nearest_rank`, `lower`, `higher`.

## After computing
Show the numbers, the command, the method, review rows and data flags. Groups side by side, not ranked. If no calculator fits, write a small script, test it on a tiny synthetic case with a known answer, and show both; if it will be reused, add it to the KPI library as a new definition.

Self-test: `python3 -m unittest discover -s references/calculators/tests` (20 tests with hand-checked expected values).
