# Choosing the solution and proving it

## Compare three intervention classes
| Class | Examples | When it wins |
|---|---|---|
| Process / ownership change | move inbound window, add peak floater, checklist at handover, SOP fix | cause is a schedule, ownership or step design |
| Deterministic rules / automation | Excel/Power Query, a calculator config, validation, a small HTML tool, an alert rule | repeatable logic, calculations, reconciliation |
| Optional AI | summarising verified numbers, classifying free-text comments for a reviewer | unstructured text where rules can't cope; always with a no-AI fallback |
For each: build cost, maintenance, likely error, reversibility, expected effect. Pick the simplest that solves the confirmed cause.

## Pilot (3–7 days, one site or shift)
- Shadow mode when possible (runs alongside, changes nothing).
- Baseline, success KPI, guardrail KPI (for example accuracy must not drop), stop rule, rollback, owner, decision date.
- Compare like with like: same weekdays, similar volume and mix; say what was controlled.
- Measure separately: preparation time saved, agreement with human review, unsupported claims, and the real operational outcome (SLA, loss). Faster reporting is not a better operation.
- Synthetic numbers are examples only and are never attributed to the company.
- End with a decision: scale / adjust / stop.

## When the fix needs a tool or website
Follow `playbooks/ops-site-builder.md` to decide the solution type and where to build and host it (frank recommendation + fallback), then write the tool spec (`ops/templates/tool-spec.md`): include the calculator config and a synthetic test file with expected numbers; the tool must reproduce the calculator's results on that file. Then use this plugin's `site-build-new` (new tool) or `site-improve` (existing tool) workflow, and `site-implement` only with explicit scope. Hosting, sharing or connecting to live systems needs separate approval.
