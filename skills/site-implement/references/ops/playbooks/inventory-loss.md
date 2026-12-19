# Inventory loss, variance and bridges

1. **KPI card:** variance = counted − expected; loss = negative variance; unit (units or value); period; which counts (cycle count, audit, month-end).
2. **Run `inventory_reconcile.py`** with the site's bridge rules in a config. Existing bridges are kept by default and only change through `ops/change-control.md` (`--review-existing` to challenge them, `--changes` to apply approved changes with a log); rules fill empty rows.
3. **Certain vs suggested:** rules that are certain by the site's convention (for example a temperature-zone move) are applied; patterns that are only likely (for example same-zone chiller move = expiry date change) are marked "suggested (confirm)".
4. **Unbridged items** go back to the user with likely causes to check: missing transfer, cancel via outbound, shorts/skips, damaged, problem bin, item moved with an ad-hoc tool, receiving error, found later in the month (missing-and-found, with old/new bin and dates).
5. **Month view:** when the monthly file arrives, combine with daily audit/outbound/shorts files; compare with earlier months side by side.
6. **Root cause:** pareto of bridge categories by units and value; then the root-cause playbook on the top category (for example why temperature-zone moves happen: replenishment path, putaway rules, labels).
