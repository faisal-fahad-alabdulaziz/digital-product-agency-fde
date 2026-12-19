# Changelog

## 0.6.1 — 2026-12-19
- Publish: platform chosen by use. Vercel Hobby is for personal, non-commercial use, so business sites and company tools go to Cloudflare Pages free (terms checked at the time), a paid plan such as Vercel Pro, or the company's own platform; the record notes the use and plan.
- Publish: real business content first (ask in one message, or clearly marked placeholders and no publishing until replaced); a clean publish folder with only the files meant to go online, scanned and released from there; the user's original folder is never edited; one message for connection steps plus confirmations when nothing is connected.
- html_health: version marker found even when the number sits inside markup (e.g. Arabic label + <bdi>); new test (12 site-check tests).
- web-agency routing table repaired (rows were split by blank lines).

## 0.6.0 — 2026-12-19 (in-place update, same name and commands)
- **Publish mode** (`playbooks/publish-website.md`): public-safety check → build and test locally (health, browser, golden) → pre-publish secrets scan → GitHub via the official connection (private by default) → Vercel, fallback Cloudflare Pages → deploy, fix from logs on failure → open and verify the live site on phone and desktop → hand over live link, repo link, summary, checks, update and rollback. Stops at every sign-in/permission step; never asks for passwords, keys or tokens; never calls a site published before verifying the live link. Arabic RTL and mobile-first by default.
- **`sitecheck/secrets_scan.py`**: blocks private keys, API tokens, credential/.env files and backend service keys; flags personal data (e-mails, Saudi mobiles, ID-like numbers, IBAN-like) and data files for review; values masked. 4 new tests (11 site-check tests in total).
- Templates: `publish-record.md`, `gitignore.txt`.
- Routing row and publish mode in site-implement; build-and-publish path in site-build-new; authorization ladder clarifies that an explicit publish request is the approval for that publish.


## 0.5.0 — 2026-12-17 (in-place update, same name and commands)
- **Site doctor** (`playbooks/site-doctor.md`): for the user's own site or tool — symptom card, reproduce on a copy, health scan, browser check, reverse-engineer the code, trace to the faulty line and the condition behind it, smallest fix on a copy, golden and regression tests, release, record. Access levels stated (own files / own live URL / someone else's site: public behaviour only).
- **Site-check tools** (`sitecheck/`): `html_health.py` (static scan: structure, lang/dir, viewport, labels, alt, duplicate ids, broken links, JS syntax via node, empty catch, eval, innerHTML with data, console.log, TODO, hard-coded thresholds, unguarded localStorage, missing version), `browser_check.py` (headless browser on phone and desktop: console/page errors, failed requests, overflow, screenshots; can drive a tool with a test file and extract its result table), `compare_outputs.py` (golden/regression test, PASS/FAIL with differences); 7 tests on a buggy tool and its fixed version.
- **Snippets**: `release-kit.js` (visible version, stamped exports, safe storage, backup/restore, on-page messages), `feedback-log.js` (local error log and user feedback, exported as a file).
- **Templates**: bug report, project memory file, release kit, bilingual user guide.
- sustain-and-evolve: after-launch learning loop (logs, feedback, bug cards, project memory).
- Skills: routing row and site-doctor modes in site-audit (diagnose) and site-implement (fix); health checks in audits of the user's own pages; new tools planned with release kit, golden test, memory file, log and user guide; site-improve reads memory, scans and logs before advising.
- Checker: also runs site-check tests and enforces description lengths (plugin ≤ 500, skills ≤ 1024).


## 0.4.0 — 2026-12-17 (in-place update, same name and commands)
- Core purpose stated in the main skill: find the real cause, then design the operations website or tool that removes it, advise frankly where to build it, and teach the build.
- New playbook `playbooks/ops-site-builder.md`: cause-first tool design; solution-type decision (single user vs shared data, logins, personal data, integrations, offline); seven platform tiers from standalone HTML to free static hosting, company Microsoft 365, Google, low-code, backend-as-a-service and IT/self-hosted, with official links and "verify pricing at time of advice"; one recommendation + fallback; frank limits; teach-the-build steps; editable configs; tool must reproduce calculator numbers.
- New playbook `playbooks/sustain-and-evolve.md`: the full 10-stage path from root cause to a sustainable, automated solution (define, root cause, contain, fix, build, prove, standardise, automate, control, improve); automation ladder (manual → template → calculator → shared tool → connected → proactive → optional AI); sustainability checklist; coaching mode (review, maturity score, next three improvements, next version); practical tips for solving, building and improving.
- Templates: `solution-roadmap.md` (one record per problem), `maturity-scorecard.md`.
- core-rules: "Be frank" section.
- Routing, site-build-new and site-improve point to the new playbook; tool spec gains platform tier, cost check date, owner, data location, exit plan and IT approval.


## 0.3.0 — 2026-12-17 (in-place update, same name and commands)
Operations mode for warehouses, fulfilment centres and dark stores, merged into the existing five skills. No new commands.

Added (in every skill's `references/`)
- `calculators/`: tested Python calculators — `kpi_engine.py` (any KPI from a JSON definition: derived fields, safe formulas, filters, parameters, group-by, paired ratios), A–Z `configs/kpi_library.json` (50 KPIs in 10 sections: inbound, inventory, waste/expiry, orders/outbound incl. OTIF and cost per order, labour incl. OT pay, OT premium and idle cost, returns, equipment, safety, space, customer), `validate.py`, `sla.py`, `late_root_cause.py`, `productivity.py`, `attendance.py`, `labor_plan.py`, `inventory_reconcile.py` (bridge challenges and approved changes with change log), `pareto.py`; 20 unit tests with hand-checked answers.
- `ops/`: operations rules, calculators guide, KPI catalogue, loss tree (units, hours, SAR), change control, dark-store pack, 8 playbooks (intake, root cause, human error, late orders/SLA, inventory loss, attendance/overtime, productivity/labour, solution and pilot), 5 templates (KPI card, diagnosis, pilot plan, error learning register, tool spec).
- Example: synthetic dark-store week.

Changed
- web-agency: operations routing rows and operations-mode map; "everything is changeable with a record" gate.
- site-audit: operations mode (read, validate, compute, root cause, human error, report checks).
- site-improve: operations mode (interventions, labour plan, pilots, change control).
- site-build-new / site-implement: operations tool specs; tools must reproduce calculator results; rules kept editable.
- core-rules: "Everything is changeable" section. Descriptions extended with operations triggers.


## 0.2.1 — 2026-12-17
- Routing: "add a feature to my existing site" → site-improve; operations-ai playbook also covers any "should we add AI / a chatbot" decision.
- Rule fixes from testing: core-rules and skills take precedence over the master prompt; language preferences keep their own scope; answer size matches the question; drafts for others are never sent; P0–P3 mapped to severity; hand-over-only and ops-data routing rows; site-improve may load architecture.md for data-sharing questions.

## 0.2.0 — 2026-12-17 (in-place upgrade, backward compatible)
Identity, entry point and command names unchanged: `web-agency` (main) + `site-audit`, `site-improve`, `site-build-new`, `site-implement`. No new commands, connectors, agents or permissions.

Added
- Six on-demand playbooks in each skill's `references/playbooks/`: audit-and-plan, design-system (typography, Arabic/Latin, accessibility), architecture (reconstruction mode), defensive-review (authorized source/config only), operations-ai (process → rules → optional AI), build-and-operate (patch / upgrade / build new, release, rollback).
- Operations FDE master prompt (Arabic original) as `references/fde-operations-prompt-ar.md`.
- Templates: `architecture-map.md`, `security-finding.md`.
- Synthetic examples: `bilingual-portfolio.md`, `operations-dashboard.md`.
- `evals/CASES.md` (19 behavioral cases) and `scripts/check_plugin.py` (structure checker).

Changed
- Main skill: Audit / Plan / Build mapping, internal-workflow table, permission gates section.
- site-audit: wider dimensions, "find what is missing", findings grouped into confirmed / code-suggested / unknown, likely-cause column, architecture, defensive and ops modes.
- site-improve: max three feature ideas with metric and risk, "what not to build", experiment-first for unevidenced features, reason + dependency per decision.
- site-build-new, site-implement: patch / upgrade / build-new classification, regressions and rollback point before edits, operating notes and release gate in the hand-over.
- core-rules: security gate, architecture gate, process → rules → AI order.
- Templates extended, not forked: issue register (observed vs inferred, likely cause, three groups), decisions (dependency, feature ideas), acceptance tests (release gate, success metric, operating notes).
- Mueen example: full deterministic chain, synthetic data only.

## 0.1.0 — 2026-12-16
First release: main entry point and four workflows, master prompt, six templates, Mueen example.
