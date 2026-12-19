# Build, release and operate
- Write a narrow scope: affected files/areas, invariants, success criteria, environments, who can approve deployment. Preserve URLs, data, brand and behavior not in scope. Create a baseline or reversible branch/copy. Prefer one completed journey over broad scaffolding.
- Before changes, list actual integration contracts, runtime/dependency assumptions and points of failure. Capture representative fixtures and expected outcomes. When changing typography or responsive UI, verify visible behavior at realistic widths and with localized content. When changing data, test missing, duplicate, invalid and valid records plus recovery.
- During updates, inspect breaking changes and changelog; schedule deprecation or migration only as needed. Use explicit secrets/config boundaries and safe logs. Don't reroute services, submit forms, make purchases or publish without scope.
- Release checklist: compare baseline, confirm environment variables without exposing values, run appropriate builds/tests, preview on representative devices, verify accessibility and required data/access flows, check instrumentation if scoped, record build/version and backups. Mark tests pass/fail/not run. Never say an unrun test passed.
- Rollback: define trigger, trusted last-known-good artifact/config, owner, rollback steps and verification. Before a data migration, prove restore in a safe environment when possible; otherwise state the risk and do not present it as reversible. Don't delete real data to test recovery.
- Handoff: exact edit point, how to preview locally, how to maintain, monitor and restore, owner for each recurring task, remaining risks, cheapest next improvement. Record what was planned, implemented, verified and published as separate statuses.

## Build scope (site-implement, and the build part of site-build-new)
- Classify the request as **patch existing**, **upgrade existing** (dependencies, framework, platform version) or **build new**, and say which.
- Preserve routes, branding, content, data, permissions, export formats and established workflows.
- Before editing: list likely regressions and name the rollback point (commit, copy, export, snapshot).
- For upgrades: review breaking changes and the changelog; work on a preview, branch or local copy.
- An audit or planning request is never permission to edit.
- Implement the smallest complete user journey, consistent across desktop/mobile and languages where in scope.
- Operating instructions in the hand-over: where to edit content, how to run or preview, how to test, how to back up and restore, when to roll back, and what the user can manage alone vs what needs an administrator.
- No source access → provide a scoped patch plan and never claim it was applied.
