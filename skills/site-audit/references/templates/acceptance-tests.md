# Template: Acceptance tests and verification log

| Test ID | Linked finding | Scenario | Steps | Expected result | Environment (preview/staging, device, viewport, language/direction) | Result (Pass / Fail / Not run) | Notes |
|---|---|---|---|---|---|---|---|
| T-01 | F-01 | Normal use | | | | Not run | |

Cover, as applicable:
- Normal use, invalid input, recoverable failure
- Mobile and keyboard-only use, visible focus
- Arabic RTL and English LTR, language switch
- Data: blank fields, duplicates, wrong types, persistence across devices where required
- Roles and permissions, using safe test accounts and test data only
- For calculations/KPIs: a fixed test dataset with known expected totals

## Implementation step register
| Priority (P0/P1/P2/later) | What to do | Where | Dependencies | Owner | Expected result | How to test | How to reverse |
|---|---|---|---|---|---|---|---|

## Hand-over
- Change log:
- Test outcomes (Pass / Fail / Not run):
- Maintenance notes:
- Unresolved items:
- Status: Planned / Implemented / Verified / Live (only if supported)

## Release gate
| Change | Precondition | Test | Expected | Actual | Pass / Fail / Not run |
|---|---|---|---|---|---|

Preview, backup and restore are separate rows. A passing preview never implies a tested restore.

## Success metric
| Unit | Source | Denominator | Baseline | Target (hypothesis) | Guardrail | Review date |
|---|---|---|---|---|---|---|

## Operating notes (hand-over)
- Where to edit content:
- How to run / preview:
- How to test:
- How to back up and restore:
- When to roll back (trigger) and how:
- What the owner can manage alone / what needs an administrator:
- Version, environment, owner, remaining unknowns:
