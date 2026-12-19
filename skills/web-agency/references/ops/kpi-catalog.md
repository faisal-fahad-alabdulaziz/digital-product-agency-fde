# KPI catalogue (A–Z, editable)

Generated from `calculators/configs/kpi_library.json` (version 1.1). Run a section with:

`python3 references/calculators/kpi_engine.py FILE --library references/calculators/configs/kpi_library.json --section <section> [--map "Their Header=standard_col"] [--param name=value] [--group shift]`

Every name, column, parameter and formula below can be changed: copy the library, edit it, and record the change (`change-control.md`). New KPIs follow the same JSON shape (see the top of `kpi_engine.py`).

Parameters (defaults, change per site): `putaway_target_h`=4, `dispatch_grace_min`=0, `hourly_rate_sar`=0, `ot_multiplier`=1.5, `total_cost_sar`=0, `incident_rate_base_hours`=200000

## inbound
Standard columns: `po_id`, `asn_qty`, `received_qty`, `damaged_qty`, `received_at`, `putaway_at`, `unit_cost`

Derived: `dock_to_stock_h` = duration_hours(received_at → putaway_at); `asn_gap_units` = abs(received_qty - asn_qty); `inbound_damage_value` = damaged_qty * unit_cost

| KPI | Unit | Formula |
|---|---|---|
| Receiving accuracy % | % | count_if() where received_qty ==col asn_qty / count() where received_qty not_blank and asn_qty not_blank × 100 |
| ASN variance units | units | sum(asn_gap_units) |
| Inbound damage % | % | sum(damaged_qty) / sum(received_qty) × 100 |
| Inbound damage value | SAR | sum(inbound_damage_value) |
| Dock-to-stock median (h) | h | median(dock_to_stock_h) |
| Dock-to-stock P90 (h) | h | p90(dock_to_stock_h) |
| Putaway within target % | % | count_if() where dock_to_stock_h <= $putaway_target_h / count() where dock_to_stock_h not_blank × 100 |

## inventory
Standard columns: `sku`, `bin`, `expected`, `counted`, `unit_cost`

Derived: `variance_units` = counted - expected; `loss_units` = max(0, expected - counted); `gain_units` = max(0, counted - expected); `loss_value` = max(0, expected - counted) * unit_cost; `net_variance_value` = (counted - expected) * unit_cost; `abs_variance_units` = abs(counted - expected)

| KPI | Unit | Formula |
|---|---|---|
| Inventory record accuracy % | % | count_if() where counted ==col expected / count() where counted not_blank and expected not_blank × 100 |
| Shrinkage units | units | sum(loss_units) |
| Shrinkage % | % | sum(loss_units) / sum(expected) × 100 |
| Gain units | units | sum(gain_units) |
| Shrinkage value | SAR | sum(loss_value) |
| Net variance value | SAR | sum(net_variance_value) |
| Absolute variance % | % | sum(abs_variance_units) / sum(expected) × 100 |

## waste_expiry
Standard columns: `sku`, `disposed_qty`, `reason`, `unit_cost`, `units_sold`

Derived: `disposed_value` = disposed_qty * unit_cost

| KPI | Unit | Formula |
|---|---|---|
| Disposed units | units | sum(disposed_qty) |
| Disposed value | SAR | sum(disposed_value) |
| Expired value | SAR | sum(disposed_value) where reason in ['Expired', 'expired', 'Expiry'] |
| Damaged value | SAR | sum(disposed_value) where reason in ['Damaged', 'damaged', 'Damage'] |
| Waste % of units sold | % | sum(disposed_qty) / sum(units_sold) × 100 |

## orders_outbound
Standard columns: `order_id`, `created_at`, `promised_at`, `dispatched_at`, `units_ordered`, `units_picked`, `mispick_units`, `cancelled`

Derived: `dispatch_late_min` = duration_minutes(promised_at → dispatched_at); `order_cycle_min` = duration_minutes(created_at → dispatched_at); `correct_units` = units_picked - mispick_units

| KPI | Unit | Formula |
|---|---|---|
| On-time dispatch % | % | count_if() where dispatch_late_min <= $dispatch_grace_min / count() where dispatch_late_min not_blank × 100 |
| Unit fill rate % | % | sum(units_picked) / sum(units_ordered) × 100 |
| Order fill rate % | % | count_if() where units_picked ==col units_ordered / count() where units_picked not_blank and units_ordered not_blank × 100 |
| OTIF % | % | count_if() where dispatch_late_min <= $dispatch_grace_min and units_picked ==col units_ordered / count() where dispatch_late_min not_blank and units_picked not_blank and units_ordered not_blank × 100 |
| Pick accuracy % | % | sum(correct_units) / sum(units_picked) × 100 |
| Order cycle time median (min) | min | median(order_cycle_min) |
| Order cycle time P90 (min) | min | p90(order_cycle_min) |
| Cancellation rate % | % | count_if() where cancelled in ['Y', 'Yes', '1', 'TRUE', 'True'] / count() × 100 |
| Orders | orders | distinct(order_id) |
| Cost per order | SAR | const($total_cost_sar) / distinct(order_id) |

## labour
Standard columns: `employee_id`, `shift`, `scheduled_hours`, `worked_hours`, `productive_hours`, `overtime_hours`, `units`, `absent`

Derived: `ot_cost` = overtime_hours * hourly_rate_sar * ot_multiplier; `ot_premium_cost` = overtime_hours * hourly_rate_sar * (ot_multiplier - 1); `idle_hours` = worked_hours - productive_hours; `idle_cost` = (worked_hours - productive_hours) * hourly_rate_sar

| KPI | Unit | Formula |
|---|---|---|
| UPH (units per productive hour) | units/h | sum(units) / sum(productive_hours) |
| Utilisation % | % | sum(productive_hours) / sum(worked_hours) × 100 |
| Absenteeism % | % | count_if() where absent in ['Y', 'Yes', '1', 'TRUE', 'True'] / count() × 100 |
| Overtime % of worked hours | % | sum(overtime_hours) / sum(worked_hours) × 100 |
| Overtime pay (full) | SAR | sum(ot_cost) |
| Overtime premium cost | SAR | sum(ot_premium_cost) |
| Schedule adherence % | % | sum(worked_hours) / sum(scheduled_hours) × 100 |
| Headcount | people | distinct(employee_id) |
| Idle hours | h | sum(idle_hours) |
| Idle cost | SAR | sum(idle_cost) |

## returns_rtv
Standard columns: `return_id`, `qty`, `reason`, `restockable`, `unit_cost`

Derived: `write_off_value` = qty * unit_cost

| KPI | Unit | Formula |
|---|---|---|
| Returned units | units | sum(qty) |
| Restock rate % | % | sum(qty) where restockable in ['Y', 'Yes', '1', 'TRUE', 'True'] / sum(qty) × 100 |
| Write-off value (not restockable) | SAR | sum(write_off_value) where restockable not_in ['Y', 'Yes', '1', 'TRUE', 'True'] |

## equipment
Standard columns: `device_id`, `down_minutes`, `incident`

| KPI | Unit | Formula |
|---|---|---|
| Device downtime (min) | min | sum(down_minutes) |
| Device incidents | incidents | count_if() where incident in ['Y', 'Yes', '1', 'TRUE', 'True'] |
| Devices with incidents | devices | distinct(device_id) where incident in ['Y', 'Yes', '1', 'TRUE', 'True'] |

## safety
Standard columns: `hours_worked`, `recordable_incident`, `lost_time_incident`

| KPI | Unit | Formula |
|---|---|---|
| Recordable incident rate (per 200k h) | per 200k h | count_if() where recordable_incident in ['Y', 'Yes', '1', 'TRUE', 'True'] / sum(hours_worked) × $incident_rate_base_hours |
| Lost-time incident rate (per 200k h) | per 200k h | count_if() where lost_time_incident in ['Y', 'Yes', '1', 'TRUE', 'True'] / sum(hours_worked) × $incident_rate_base_hours |

## space
Standard columns: `bin`, `occupied`

| KPI | Unit | Formula |
|---|---|---|
| Bin occupancy % | % | count_if() where occupied in ['Y', 'Yes', '1', 'TRUE', 'True'] / count() × 100 |

## customer
Standard columns: `order_id`, `complaint`, `refund_sar`

| KPI | Unit | Formula |
|---|---|---|
| Complaints per 1,000 orders | per 1k | count_if() where complaint in ['Y', 'Yes', '1', 'TRUE', 'True'] / distinct(order_id) × 1000 |
| Refunds value | SAR | sum(refund_sar) |

## Notes on definitions
- Fill rates, OTIF and cost per order include cancelled orders unless you add a filter such as `["cancelled", "not_in", ["Y"]]`; OTIF here means on time and complete, add `["mispick_units", "==", 0]` for on time, complete and accurate. Change and record as your site defines them.
