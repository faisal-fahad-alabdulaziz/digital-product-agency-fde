---
name: site-audit
description: >
  This skill should be used when the user wants a read-only review of a website or web app, or wants
  the cause of a bug in their own site or tool found ("the numbers are wrong", "find the bad code", "ليش الأداة تغلط"):
  "audit this site", "review my website", "what's wrong with this page", "check my landing page",
  "UX/accessibility/SEO review", "راجع الموقع", "قيّم موقعي", or simply pastes a URL with no
  other instruction. It inspects, documents and recommends, and never edits anything. In operations mode
  it reads warehouse/dark-store files and reports, computes KPIs and losses with tested calculators, and
  finds the real root cause ("analyse this export", "calculate shrinkage", "check this report", "حلل الملف").
metadata:
  version: "0.6.1"
---

# Audit workflow (read-only)

Read `references/core-rules.md` first. Authorization is **level 0: read-only**, whatever tools are available. Do not edit, submit forms, create accounts, place orders or message anyone.

## Steps

0. Read `references/playbooks/audit-and-plan.md` (Audit scope). Load `design-system.md`, `architecture.md`, `defensive-review.md` or `operations-ai.md` from `references/playbooks/` only when the modes below apply.
1. **State scope and assumptions** in one or two lines (mode = Audit, what was provided, what is assumed). Ask at most three high-impact questions, only if the answers would change the recommendation; keep working meanwhile.
2. **Read the actual site.** Fetch the real pages; read actual copy and files. Identify navigation, footer, key entry points and the main journey. Inspect a representative sample of key page types, not everything, and record each URL and view inspected. Check desktop and mobile where possible; check Arabic RTL and English LTR when the site serves both. If a page is inaccessible, record what and what alternate evidence would unblock it (screenshots, export, access).
3. **Build the site and task map** with `references/templates/site-task-map.md`. For an operations app, use the role → trigger → inputs → decision → handoff → exception → output table.
4. **Walk the main journey** start to finish and note every point of friction with its evidence label.
5. **Apply only the dimensions the project needs** (content, navigation, accessibility, mobile, performance, public SEO, analytics coverage, data reliability, operational effort, maintainability, defensive security), and **look for what is missing**: unhandled exceptions, broken handoffs, missing confirmation or rollback, duplicate steps, missing measurement, steps that could be removed instead of automated. Detail per lens (section 3 of `references/master-prompt.md`): product and content; UX and visual design; accessibility and localization; search (public sites only; internal tools get in-tool navigation/search instead); performance and reliability (hypotheses unless measured — state tool, device/profile, metric, limits); engineering/data/maintenance (only with source access, never infer the stack); business and operations baseline. Mention any material lens that could not be checked.
6. **Register findings** in `references/templates/issue-register.md` (ID | URL or file | evidence | observed vs inferred | impact | severity | confidence | likely cause | fix | acceptance test), ranked by severity and grouped into confirmed defects, weaknesses suggested by code/config, and unknowns. Weak evidence → verification step.
7. **Diagnose the top problems** (section 5): symptom vs cause, up to three competing explanations, what supports/disproves each, the smallest test that separates them. Call a cause confirmed only with evidence. Add short-term containment plus durable fix.
8. **Decide** Keep / Fix / Remove-Merge / Add / Defer with `references/templates/decisions-kfrad.md`; split into do-yourself / automate / needs approval. Give one recommendation and a fallback; compare targeted repair, redesign on same stack, and rebuild when credible. Default to improving the existing site.
9. **Platforms** only if the user asked where to build/host/edit, or a finding requires it: `references/templates/platform-comparison.md`, with official links checked and dated, or "pricing and features not verified".
10. **AI** only if it clearly helps (section 7); otherwise say the simpler alternative wins.
11. **Report** with `references/templates/answer-format.md`. Close with the next three actions and the phased backlog (P0 stop breakage → P1 main journey → P2 quality → later).

## Modes inside the audit
- **Site doctor (diagnose)** — the user's own site or tool is broken or gives wrong results, or they ask to find bad code / reverse-engineer it: follow `references/playbooks/site-doctor.md` steps 1–5 (symptom card, reproduce on a copy, health scan with `references/sitecheck/html_health.py`, browser check with `references/sitecheck/browser_check.py`, architecture map, trace to the root cause with evidence). Report the cause, the proposed minimal fix as a diff, and the tests that would prove it; the fix itself is `site-implement` with scope.
- **Health checks in any audit of the user's own pages or tools**: run `html_health.py` on the files and `browser_check.py` on the page (phone and desktop) and include their findings with evidence; if a tool is unavailable, mark those checks Not run.
- **Architecture reconstruction** — when the user asks how the app works, why a defect happens, or shares their own source: follow `references/playbooks/architecture.md` and `references/templates/architecture-map.md`. Public sites: visible behavior only.
- **Defensive security review** — only for source/config the owner provides: follow `references/playbooks/defensive-review.md` and `references/templates/security-finding.md`. For a bare URL, security observations stay passive (for example HTTPS, visible mixed content, exposed contact data); a request to attack or exploit gets the safe alternatives listed in the playbook.
- **Operations mode** (warehouse / dark-store files, reports, KPIs, losses, errors) — keeps step 1 (scope line), skips `audit-and-plan.md`, and replaces steps 2–11 with: read `references/ops/operations-rules.md`, `references/ops/playbooks/intake.md` and `references/ops/playbooks/root-cause.md` → validate and compute with `references/calculators/` following `references/ops/calculators-guide.md` (any KPI via the KPI engine and `references/ops/kpi-catalog.md`; losses in units, hours and SAR via `references/ops/loss-tree.md`) → slice and Pareto → pain points with evidence labels → real root cause (up to three hypotheses with cheapest tests) → human error by type and condition, never by person (`references/ops/playbooks/human-error.md`) → report in the format set in operations-rules. Load the domain playbook (late-orders-sla, inventory-loss, attendance-overtime, productivity-labor) and `references/ops/dark-store.md` when relevant. Checking a report or AI summary: recompute every number, mark each claim correct / wrong / unsupported, remove blame without evidence, corrected draft not sent. Proposed changes to rules or bridges follow `references/ops/change-control.md`.
- **Design / typography focus** — follow `references/playbooks/design-system.md`.

## When tools are limited
If only a text-extraction fetch is available (no raw HTML, rendering or mobile viewport), say so in Inspection coverage, mark markup, visual and RTL checks Not verified, and convert them into verification-step findings rather than defects.

## Arabic / RTL checklist (when relevant)
`dir="rtl"` and `lang` set correctly per page; mirrored layout, icons and arrows; mixed-direction text (numbers, Latin brand names, URLs, phone numbers) renders in order; Arabic font legibility and line height; form fields and validation messages aligned and translated; language switch keeps the user on the equivalent page; no clipped text on mobile.

## Quality bar
Every important finding has: ID, page/journey, labeled evidence, impact, confidence, severity, fix, effort, acceptance test. No invented metrics, no implied full crawl, no compliance claims.
