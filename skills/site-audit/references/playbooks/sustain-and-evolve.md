# From root cause to a sustainable, automated solution — and how to keep improving it

Use after a fix or tool exists, or when the user asks "how do we develop this", "how do we improve it", "make it permanent/automatic", "what next", "give me tips". Covers every stage, small and big, from the root of the problem to the best final solution. Be frank at each stage about what is worth doing and what is not.

## 1. The full path (one record per problem: `templates/solution-roadmap.md`)
| Stage | Question | Output |
|---|---|---|
| 1. Define | What exactly is wrong, measured how? | KPI card + baseline from the calculators |
| 2. Root cause | Why does it keep happening? | confirmed cause (evidence), trigger vs condition |
| 3. Contain | How do we stop the bleeding this week? | containment action, owner, date |
| 4. Fix | What removes the cause? | process / rule / tool decision (simplest that works) |
| 5. Build | Where and how is it built? | platform choice and build (`ops-site-builder.md`) |
| 6. Prove | Did it work? | 3–7 day pilot, same KPI, guardrail, decision |
| 7. Standardise | How does everyone do it the same way? | SOP, one-page job aid, training, owner |
| 8. Automate | What still needs a person that a rule or system could do? | next step on the automation ladder |
| 9. Control | How do we know if it slips back? | KPI watched on a cadence, alert threshold, reaction plan |
| 10. Improve | What is the next best improvement? | improvement backlog, version plan |

Never skip from 2 to 8: automating an unproven fix makes the wrong thing faster.

## 2. The automation ladder (move up one step at a time)
| Level | What it looks like | Move up when |
|---|---|---|
| 0 Manual | person builds the report or check by hand | the steps are repeatable and the rules are agreed |
| 1 Template | fixed Excel/form with formulas and checks | the same template is used every week without changes |
| 2 Calculator | a tested script or single-file HTML tool: upload → result | several people need it, or copies drift |
| 3 Shared tool | one link or company system (SharePoint/Lists/Sheets/web app), one version for all | data must be shared, tracked, or approved |
| 4 Connected | data arrives automatically from WMS/ERP/exports; scheduled runs | the manual upload is the main remaining effort and IT approves access |
| 5 Proactive | alerts on thresholds, suggested actions, dashboards with drill-down | the team acts on alerts reliably; alerts are rare and meaningful |
| 6 Optional AI assist | AI drafts summaries or classifies free text for review | rules cannot cope with free text; calculator stays the source of numbers |

Say frankly when a higher level is not worth its cost or maintenance.

## 3. Making it sustainable (so it survives people leaving and busy weeks)
- **Owner and backup owner** named; a short operations manual (use, update, back up, restore, roll back).
- **Rules in editable config**, versioned, with a change log (`ops/change-control.md`).
- **Test file with expected numbers** kept with the tool; run it after every change.
- **Standard work:** SOP step, one-page job aid at the point of use, short training, shift handover note.
- **Control plan:** KPI, cadence (daily/weekly), threshold, who reacts and how; review in the regular meeting.
- **Data hygiene:** validation before every run; review rows handled, not ignored.
- **Exit plan:** export format and where data lives, so the tool can be replaced without losing history.

## 4. Helping the user develop it (coaching mode)
At each review (weekly or monthly, or when asked):
1. Read the current version, the KPI trend from the calculators, open review rows, and user feedback (what is slow, confusing, skipped, or worked around).
2. Score maturity with `templates/maturity-scorecard.md`.
3. Propose **the next three improvements**, each with: problem it solves (evidence) · expected effect on the KPI · effort S/M/L · risk · how to test. One recommendation first.
4. Plan the next version: what changes, the test, the rollback, the release note.
5. Teach as you go: explain the why behind each change so the user can make the next one alone.

## 4b. After launch: listen and learn
- Add the local error log and feedback button (`sitecheck/snippets/feedback-log.js`); users export the log and send it to the owner. Nothing is sent automatically.
- At each review, read the exported logs and feedback together with the KPI trend; turn repeated errors into bug cards (`templates/bug-report.md`) and fix them with the site-doctor (`playbooks/site-doctor.md`).
- Keep the project memory file (`templates/project-memory.md`) current so each session starts where the last one stopped.
- Ship every change with the release kit (`templates/release-kit.md`) and a user guide in Arabic and English (`templates/user-guide.md`).

## 5. Tips that apply almost always
**Solving the problem**
- Measure before and after with the same definition; change one thing at a time when you can.
- Fix the condition, not the person; error-proof before retraining.
- Containment is not the fix; put a date on the durable fix.
- Smaller, faster pilots beat big launches.

**Building and developing the tool**
- One job per screen; the main action obvious; Arabic RTL and English both tested on a phone.
- Rules and thresholds in config, not code; version numbers and release notes on every change.
- Validate input and show clear messages for wrong files; never let a wrong file produce a silent wrong number.
- Keep the test file and expected results; re-run them on every release.
- Back up data; know how to restore before you need it.
- Prefer boring, well-supported platforms the company already pays for; avoid tools only one person understands.

**Improving the operation**
- Visual management: the right number visible where the work happens.
- Standard work and clean handovers between shifts.
- Review the top loss (Pareto) every week; work on one or two items, not ten.
- Celebrate fixed causes, not heroics; share what worked with the other sites side by side, not as a ranking.

**Being honest**
- Say when the data cannot answer the question, when a tool is not worth it, when IT/budget is needed, and when the fix did not work.
