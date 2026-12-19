# Loss tree: where an operation loses units, time and money

Every department can compute its own losses with the KPI library (`calculators/configs/kpi_library.json`). Convert to SAR when unit cost or rates are available; otherwise report units and hours and say what cost data would turn them into money.

| Area | Loss | How to compute (library section / calculator) | Money conversion |
|---|---|---|---|
| Inbound | ASN variance, inbound damage, slow dock-to-stock | `inbound` | damage qty × unit cost; hours × labour rate |
| Inventory | shrinkage, unexplained variance, IRA gaps | `inventory`, `inventory_reconcile.py` | loss units × unit cost |
| Waste / expiry | expired, damaged, disposed | `waste_expiry` | disposed qty × unit cost |
| Orders / dispatch | late orders, short picks, mis-picks, cancellations | `orders_outbound`, `sla.py`, `late_root_cause.py` | refunds/credits, penalties, re-delivery cost |
| Returns / RTV | non-restockable returns, write-offs | `returns_rtv` | write-off value |
| Labour | idle hours, overtime premium, absenteeism, rework | `labour` (Idle cost, Overtime premium cost), `attendance.py`, `labor_plan.py` | idle hours × base rate; OT premium = OT hours × base rate × (multiplier − 1). Full OT pay is a cost, not all of it a loss |
| Equipment | device downtime and incidents | `equipment` | downtime minutes × affected staff × rate |
| Safety | recordable and lost-time incidents | `safety` | lost hours; cost per company policy |
| Space | empty or blocked bins | `space` | per company cost model |
| Customer | complaints, refunds | `customer` | refund value |
| Human error | repeated error types | `pareto.py` on error log (by count and by minutes/units) | minutes × rate; units × cost |

## Method
1. Compute each relevant loss for the same period, in units, hours and SAR where possible.
2. Put each area's result in one table (area, units, hours, SAR, source command) and run `pareto.py --col area --weight sar` on it. Show areas side by side; Pareto across areas by SAR (or hours) to find the few that carry most of the loss.
3. Run the root-cause playbook on the top one or two, then the solution and pilot playbook.
4. Report total quantified loss, what is not yet quantified, and the data that would quantify it.
