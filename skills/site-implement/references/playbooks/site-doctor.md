# Site doctor: find and fix the problem inside a site or tool, from the root

Use when something in the user's own site or tool is broken, wrong, slow or confusing: "the numbers are wrong", "the button does nothing", "it breaks on mobile", "find the bad code", "reverse-engineer my tool", "ليش الأداة تطلع أرقام غلط", "دوّر الأخطاء في الموقع".

## Access decides depth (say which applies)
| Access | What is possible |
|---|---|
| The user's own files / repo / single-file tool provided | full reverse engineering of the code, runtime tests in a headless browser, root cause to the exact line, fix on a copy, regression tests |
| The user's own live site (URL only) | ask for the files first (most reliable); otherwise load it read-only in the browser check (may be blocked by the workspace network: then use the user's browser if available, or mark Not run), console errors, screenshots, visible behaviour; the code that the browser receives can be read; server code cannot |
| Someone else's site | public behaviour only, as an audit; no fixes, no probing, no attacks (`defensive-review.md` rules) |

## Steps
1. **Symptom card** (`templates/bug-report.md`): what the user saw, expected vs actual, where, which version, how often, sample input. Make a synthetic copy of the input; never use real personal data in tests.
2. **Reproduce** on a copy: run the tool with the same input (`sitecheck/browser_check.py --upload … --click … --extract …`). If it cannot be reproduced, say so and list what to collect (file, steps, screenshot, browser).
3. **Health scan** (`sitecheck/html_health.py`): structure, accessibility, broken links, JS syntax, swallowed errors, unsafe HTML building, hard-coded rules, storage risks, missing version. Then the browser check on phone and desktop: console and page errors, failed requests, overflow, screenshots.
4. **Reverse-engineer the code** (`playbooks/architecture.md` + `templates/architecture-map.md`): entry point → events/handlers → parsing → rules/calculations → state/storage → rendering/export. Mark each part Verified (read and/or exercised) or Unknown.
5. **Trace the symptom to the cause:** follow one failing input step by step through that map; compare with the correct result (from the calculators or a hand-worked case). Keep up to three hypotheses with the cheapest test that separates them; a cause is Confirmed only when a test shows it. Distinguish the faulty line from the condition that let it ship (no test file, no version, silent catch).
6. **Fix on a copy, smallest change that removes the cause** (with explicit edit scope; otherwise give the patch as a diff and steps). Preserve behaviour, layout, URLs, data formats and brand outside the fix. Move business rules to an editable config while there if they were hard-coded.
7. **Prove it:** golden test with `sitecheck/compare_outputs.py` (expected from the calculators) → must PASS. Totals can hide wrong rows (a right count made of the wrong orders), so also compare **row level** when the tool can show or export per-row results: the calculator's `--out` rows vs the tool's rows, keyed by order/SKU id; re-run the health scan and browser check → no new issues; add the failing input as a permanent regression case.
8. **Release** with `templates/release-kit.md`. A bug fix needs at least: new version shown, changelog line, tests re-run, backup of the previous version, rollback note. The snippets (backup/restore, feedback log) and the user guide are recommended at the next feature release, not forced into a one-bug fix: new version number, changelog, backup of the previous version, rollback steps. Publishing or replacing the copy people use needs the user's approval.
9. **Record** in the project memory file (`templates/project-memory.md`): symptom, root cause, fix, test, version.

## Report
For an Arabic operations manager, nest this report inside the six-part order of `fde-operations-prompt-ar.md` (cause and evidence in parts أ–ب, the fix and tests in part د).
Symptom → reproduced? → root cause (Confirmed with evidence, file/line) → why it happened (condition) → fix (diff) → tests (Pass / Fail / Not run) → other issues found (ranked) → next version plan. Be frank about anything not checked.
