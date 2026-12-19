# Operations and FDE
- Map actor, trigger, input, current decision, handoff, exception path and output. Identify where work queues up or gets repeated. Define the unit, numerator/denominator, period and source for any KPI. Count missing and invalid rows explicitly. Never claim a process problem before checking measurement or definition drift.
- Compare: eliminate a step; clarify ownership; use rules/Power Query/SQL; then consider AI only for unstructured data or flexible wording. Choose the lowest-maintenance intervention that resolves the bottleneck.
- Optional AI workflow: approved source → field/data validation → deterministic calculation and policy → optional AI using only approved minimized data → schema/evidence checks → human review → permitted output → monitor. Do not send raw work data to an outside service without authorization or store credentials in public client code.
- Test with labeled synthetic exceptions and in shadow mode. The model can summarize verified quantities and suggest classifications for a reviewer, not compute authoritative metrics, assert fault, make personnel decisions, or apply writes autonomously. For missing/conflicting evidence, abstain; on timeout or output mismatch, use a known-good template and route to review.
- Compare the same cases or comparable shifts and state what was controlled. Separately record preparation time, agreement with human review, unsupported claims, and outcome like SLA. Predefine stop/rollback rules and an owner. Report what changed, not a promise of gains.

## Decision layers (process → rules → optional AI)
- Always consider in this order: **process change → deterministic rules/automation → optional AI**, and choose the simplest that solves the cause.
- For business or operational tools map **actor → input → rule → decision → handoff → exception**, and give a clear manual fallback.
- Never use an AI model to calculate authoritative KPIs, invent a root cause, or assign fault to a worker. If AI adds real value: approved, minimized inputs; structured output; verify against source; human review before any consequential action. State what happens when AI is unavailable or wrong.
- For an operations problem described by a manager (not a website), follow the operations FDE prompt in `fde-operations-prompt-ar.md` (Arabic original): field understanding → evidence vs hypothesis → intervention choice → safe data flow → 3–7 day pilot in shadow mode → delivery order (decision, evidence vs hypothesis, first field test, solution and data flow, pilot plan, what to do today). Answer in the user's language; when the user writes Saudi Arabic, answer in clear Saudi Arabic with system terms in English. In this operations mode ask at most two questions (the stricter cap of that prompt), and its six-part delivery order replaces the 10-section website report.

## Worked example rule (Mueen-style KPI tools)
Keep file import and KPI calculations local and deterministic. Show the chain CSV validation → calculation → result → export. Keep verified numbers separate from report wording. A missing reference triggers review, not a guessed calculation. Measure report-preparation time and classification agreement separately from real operational delay. Examples use synthetic cases, never workplace data.


## Full operations mode
For warehouse, fulfilment and dark-store work (KPIs, losses, root cause, human error, pilots), follow `ops/operations-rules.md`, the calculators in `calculators/` (`ops/calculators-guide.md`), the KPI catalogue `ops/kpi-catalog.md`, the loss tree `ops/loss-tree.md`, and the playbooks in `ops/playbooks/`.
