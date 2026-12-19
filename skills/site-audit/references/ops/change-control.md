# Change control: everything can change, with a record

Applies to KPI definitions, thresholds, targets, rules and configs (late-order rules, bridge rules, attendance rules, KPI library), bridges in loss files, templates, playbooks and SOP steps.

1. **Propose** the change with its evidence: what is wrong or better, data behind it, expected effect.
2. **Show the impact before applying:** run the calculator with the old and the new definition on the same file and show both results side by side.
3. **Approve:** the owner named by the user (supervisor, manager, finance) approves. No approval → it stays a proposal.
4. **Apply and record** in a change log: date · item · old → new · reason/evidence · approved by · version. Configs carry a version field; keep the previous file for rollback.
5. **Re-verify** after the change on the test file and on the next real period.

## Bridges in loss files
- Existing bridges are kept by default but can be challenged: `inventory_reconcile.py --review-existing` lists every row where the rules disagree with the existing bridge.
- Approved changes are applied with `--changes changes.csv` (sku, new_bridge, reason, approved_by); the output keeps the original column and adds `result_bridge` plus a `change_log`. Changes without reason or approver are not applied and are listed.
- Nothing is overwritten silently; the original file is never edited in place.
