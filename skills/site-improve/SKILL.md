---
name: site-improve
description: >
  This skill should be used when the user has an existing website or web app and wants it made
  better: "improve my site", "fix my website", "redesign this page", "get more sign-ups/bookings",
  "make it work on mobile", "plan the fixes", "حسّن موقعي", "طور الموقع". It preserves what works,
  fixes the most important issues first and produces a prioritized, testable plan. It does not
  edit files unless the user separately gives explicit implementation scope. In operations mode it fixes
  warehouse/dark-store problems: intervention choice, labour plans, 3–7 day pilots ("how do we fix this",
  "وش الحل", "نجرب الحل", "كيف نطوّره", "نصايح للتحسين", "نخليه مستدام ومؤتمت").
metadata:
  version: "0.6.1"
---

# Improve Existing workflow

Read `references/core-rules.md` first. Default authorization is **read-only planning**. If the user gives explicit edit scope and access, finish the plan, then hand the P0/P1 items to the `site-implement` workflow.

This is the **Plan** action. Read `references/playbooks/audit-and-plan.md` (Plan scope) first; add `design-system.md` for visual/typography work, `operations-ai.md` for ops tools, and `architecture.md` when the problem is where data lives, sharing between users or devices, or infrastructure, all in `references/playbooks/`. For narrow requests, skip steps that do not apply (see "Answer size" in core-rules.md).

## Operations mode
When the user asks how to develop, improve, sustain or automate an existing solution or tool, or wants tips: read the project memory file if one exists (`references/templates/project-memory.md`), run the health scan and browser check on the tool when its file is available (`references/sitecheck/`), read any exported error/feedback log, then follow `references/playbooks/sustain-and-evolve.md` (full path record in `references/templates/solution-roadmap.md`, maturity score in `references/templates/maturity-scorecard.md`, next three improvements with evidence, effort and test, and the next version plan).

For warehouse / dark-store problems: start from a diagnosed cause (or run the site-audit operations mode first; otherwise label the fix as targeting a hypothesis), then follow `references/ops/playbooks/solution-and-pilot.md` and `references/ops/operations-rules.md`: compare process / rules / optional AI per pain point, containment now and durable fix next, labour plan with `labor_plan.py` when staffing is involved, a 3–7 day pilot (`references/ops/templates/pilot-plan.md`) measured with the same calculator commands as the baseline, any rule or definition change through `references/ops/change-control.md`, drafts for the team never sent, and at most three actions for today. If the fix needs a tool, follow `references/playbooks/ops-site-builder.md` (solution type, where to build, frank advice, teach-the-build), write `references/ops/templates/tool-spec.md`, and continue with `site-build-new`.

## Steps

1. **Baseline first.** Run the audit steps (inspect real pages, map tasks, walk the main journey, labeled evidence) at the depth the goal needs — see the `site-audit` workflow or sections 2–3 of `references/master-prompt.md`. If a recent audit exists in the conversation, reuse it instead of repeating it.
2. **Define the target outcome and baseline metric**: task completion, time to complete, form failures, manual corrections, support requests, conversions — real data only when available and authorized; otherwise name the metric and how to start collecting it.
3. **Root cause** for the top problems (section 5): symptom vs cause, ≤3 competing explanations, discriminating test, containment + durable fix. If a requested feature is a workaround, name the underlying problem and the cleaner fix.
4. **Choose the solution class** for each: (1) process/UX fix, (2) rules and conventional automation, (3) AI only where it beats rules, with a no-AI fallback.
5. **Decide** with `references/templates/decisions-kfrad.md`, each line with reason **and dependency**. Protect valuable brand elements, URLs and content. Before removing anything, check SEO, links, users and dependencies and propose redirects/migration. Compare targeted repair vs redesign on same stack vs rebuild; default to the smallest change that delivers the result; never swap domain, hosting, database or technology for fashion.
5b. **Ideas:** at most three new feature ideas, each tied to a real friction point (who benefits | problem | smallest testable version | metric | effort | risk), then what not to build and why. A feature requested without evidence becomes a small experiment, not a build.
6. **Target experience**: proposed page structure or revised workflow, key copy and interaction changes, priority mobile and RTL requirements. Be page-specific.
7. **Platforms** only if needed (`references/templates/platform-comparison.md`), including whether the current site and domain can be kept.
8. **Implementation plan** (section 8) in the step register of `references/templates/acceptance-tests.md`: what | where | dependencies | owner | expected result | how to test | how to reverse. Order P0 → P1 → P2 → later. Effort as S/M/L with assumptions; no invented dates.
9. **Acceptance tests** for every P0/P1 change, so success is provable.
10. **Report** with `references/templates/answer-format.md`; next three actions first in section 9.

## Guardrails
- Status of all proposed work is **Planned** until something is actually changed and tested.
- Separate: what the user can do themselves, what can be automated, what needs owner/admin/vendor approval.
- For operations apps, keep KPI calculations deterministic (see `references/examples/mueen-ops-app.md`).
