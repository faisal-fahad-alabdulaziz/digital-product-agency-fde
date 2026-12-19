# Dark store / quick-commerce pack

Use when the site is a dark store, micro-fulfilment centre or quick-commerce warehouse. All conventions below are **examples to confirm with the site**, not universal facts.

## Common terms
Late order / Late SLAM (order dispatched after its promised slot; versions of the flag may differ) · picklist · tote · bin · putaway · replenishment · inbound / receiving (vendor or network transfers) · RTV (return to vendor) · liquidation · shorts / skips · cycle count · network loss · bridge (explained variance category) · UPH / TPH · PDA · rush hour / peak · handover.

## Typical structure
- Temperature zones: ambient, chiller, freezer. Moves between temperature groups are usually a process/control issue; same-zone moves in chillers often relate to expiry/date changes (confirm per site).
- Bin codes often encode the zone (example: a letter after a prefix such as `P-1-C…` chiller, `P-1-F…` freezer, `P-1-V…` ambient). Encode the site's real convention in `calculators/configs/bridges.example.json`.
- Problem bins (for example codes containing `PBLM`) need their own bridge.
- Night windows often carry inbound/receiving pressure; daytime peaks carry order-volume pressure.

## Usual weekly cycle
Late-order root-cause table · SLA by shift/hour · loss/bridges (daily audit + month-end file) · attendance/overtime for payroll · productivity vs target · error learning register review.

## Guardrails
Show branches/shifts side by side, not ranked. Keep any site's real data out of shared examples.
