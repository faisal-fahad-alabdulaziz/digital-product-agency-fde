# Digital Product Agency + FDE

A reusable plugin that turns Claude into your lead digital product agency and forward deployed engineer for **any** website or web app.

## What it does
One entry point, **web-agency**, reads your request and routes it to one of four workflows:

| Workflow | Use it when | What you get |
|---|---|---|
| **Audit** (`site-audit`) | You share a URL, screenshots or repo and want a review | Read-only inspection, site/task map, ranked findings, Keep/Fix/Remove/Add/Defer, next actions |
| **Improve Existing** (`site-improve`) | You want an existing site made better | Root causes, target experience, prioritized plan (P0→P1→P2) with acceptance tests |
| **Build New** (`site-build-new`) | No site yet | Users, journeys, content, MVP, then a platform shortlist and plan |
| **Implementation** (`site-implement`) | You explicitly authorize changes in a named scope | Changes on a copy/branch/preview, tests (Pass/Fail/Not run), hand-over; publish steps listed but not run |

Inside the actions, extra modes switch on only when needed: **architecture reconstruction** (how the app works, normal and failure flows, where a defect lives), **defensive security review** (only for source/config you own and provide; never attacks or scans), **design and typography** (Arabic + Latin), and **operations and optional AI** (process first, then rules, AI last; KPIs always deterministic). Think of it as Audit = site-audit, Plan = site-improve, Build = site-implement (site-build-new covers planning and building a brand-new site).

Every workflow carries the full master prompt, the operations FDE prompt (Arabic) and these templates: site/task map, issue register, Keep/Fix/Remove/Add/Defer decisions, platform comparison, acceptance tests, report skeleton, architecture map, security finding. An optional worked example (Mueen, an internal operations app) shows how KPI calculations stay deterministic and AI stays optional.

## Operations mode (warehouses, fulfilment, dark stores) — new in 0.3.0
Same commands, now also for running an operation end to end:
- **Reads your work:** Excel/CSV exports, reports, emails, task lists or a typed description (read-only).
- **Computes everything with tested calculators:** any KPI through the KPI engine and an A–Z library (inbound, inventory and shrinkage, waste/expiry, OTIF and fill rate, cycle time, cost per order, UPH, utilisation, absenteeism, overtime hours and cost, returns, devices, safety, space, complaints), plus SLA, late-order root cause, attendance, labour plan, inventory bridges and Pareto. Losses in units, hours and SAR.
- **Finds the real root cause** and **learns from human error** by process and condition, never by blaming people.
- **Fixes and proves it:** simplest intervention, 3–7 day pilot, then a tool or site through site-build-new / site-implement.
- **Everything is changeable:** every KPI definition, threshold, rule, bridge and config can be changed with a recorded reason and approver; nothing changes silently.
Try: `حلل ملف التأخير هذا وطلع لي السبب الجذري`, `Calculate all our losses in SAR from these files`, `Review the existing bridges in this count file`.

## Safety defaults
- A bare URL means **read-only** review.
- Edits only with explicit scope and access, in a safe workspace.
- Publishing, DNS, deleting real data, paid subscriptions or contacting anyone need **separate approval**.
- Never asks for passwords or keys in chat.
- Reports reply in the language you write in (Arabic in → Arabic out).

## Update from an earlier version
Add the new `.plugin` file the same way as before; it has the same name, so it replaces 0.1.0 instead of installing a second copy. To roll back, add the 0.1.0 `.plugin` file again. See CHANGELOG.md.

## Setup
1. Open the `.plugin` file card in Claude and press the button to add the plugin (if your organization allows adding plugins).
2. Start a chat and say, for example:
   - `Audit https://example.com`
   - `راجع موقعي https://example.sa — الجمهور عربي وإنجليزي`
   - `Improve the booking flow on my site, goal: more completed bookings`
   - `Implement F-01 and F-03 in the attached repo on a new branch`
3. Optional context to paste for better results:
   - Website URL, screenshots, source files or repository
   - Mode: Audit / Improve existing / Build new / Implementation
   - Purpose and most important user action
   - Audience and languages
   - Budget, deadline, current platform, non-negotiables
   - Success measure and evidence
   - Access and actions you authorize (default: read-only)

No connectors, background agents or extra permissions are required.

## Maintenance note
Each skill carries its own identical copy of the shared references (master prompt, core rules, templates, example) so every workflow works on its own. When you change one, change all five copies the same way.

## Tested (0.1.0)
Tested on 16 Dec 2026 with three cases: URL-only audit, Arabic RTL page, and an operations app with deterministic KPIs. Rule gaps those runs exposed were fixed in this version.
