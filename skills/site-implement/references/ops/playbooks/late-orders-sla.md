# Late orders and SLA

1. **KPI card first:** what counts as late (promised vs actual time, which timestamp), which orders are eligible (filters such as a late-flag version), grace minutes, period.
2. **Compute** with `sla.py` (on-time %, late counts, late-minute P50/P90, by shift/hour/zone). Missing timestamps go to review.
3. **Root-cause classification:** if the site has an agreed method, encode it in a config for `late_root_cause.py` (time windows, field rules, percentile splits) and run it. Time windows are start-inclusive and end-exclusive unless `end_inclusive` is set; the percentile population defaults to orders not yet classified. Confirm both with the owner. The example config shows a three-cause dark-store method; replace it with the site's own. Never invent new causes outside the agreed list; propose additions separately as hypotheses.
4. **Late rate needs the eligible population** (all orders in the period, not only late-flagged ones). If only late orders are available, report shares of late orders and ask for the full order export, or use `sla.py` when promised and actual times exist.
5. **Slice** late orders by hour of picklist creation, order size, temperature zone, inbound windows, staffing per hour, device incidents. Compare late rate (late / eligible), not counts alone.
6. **Typical conditions to test:** volume peaks above picking capacity; inbound/receiving overlapping with picking; pickers all engaged; replenishment gaps; device hangs/swaps; long walk paths or split picks; staffing gaps at shift handover.
7. **Containment examples:** shift start times aligned to volume curve; inbound windows moved away from peaks; floater during peak hours; device spare pool.
8. **Report:** counts and % per cause from the calculator, thresholds and methods, data-quality flags (period, missing values), then hypotheses and the next test. Do not rank shifts or name people.
