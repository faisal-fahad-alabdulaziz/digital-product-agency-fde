# Site check tools (read-only checks and golden tests)

Run from the active skill folder with `python3 -I references/sitecheck/<tool>.py …`. Each prints JSON; nothing is modified.

| Tool | Use | Needs |
|---|---|---|
| `html_health.py PAGE.html [--site-root DIR]` | static scan: structure, lang/dir, viewport, charset, labels, alt, duplicate ids, heading order, broken local links, JS syntax, empty catch, eval, innerHTML with data, console.log, TODO, alerts, hard-coded thresholds, localStorage without guard, missing version marker | Python; `node` for syntax (else "not checked") |
| `browser_check.py PAGE.html|URL [--upload "#sel=file"] [--click "#sel"] [--extract "#table" --extract-csv out.csv]` | real headless browser on phone 390×844 and desktop 1280×800: console/page errors, failed requests, overflow, lang/dir, screenshots; can drive a tool with a test file and read its result table | Playwright + Chromium (else "not run") |
| `secrets_scan.py PROJECT_DIR [--allow "public@contact"]` | **pre-publish scan**: private keys, API tokens, `.env`/credential files, backend service keys (BLOCK), personal data (e-mails, Saudi mobiles, ID-like numbers, IBAN-like) and data files (REVIEW); values masked; exit code 1 when blocking | Python |
| `compare_outputs.py EXPECTED.csv ACTUAL.csv --key COL [--cols …] [--tolerance 0.01]` | golden/regression test of a tool's output against the calculators' expected table: PASS / FAIL with differences | Python |

Self-test: `python3 -m unittest discover -s references/sitecheck/tests` (11 tests: a buggy tool and its fixed version, and the pre-publish scan).
Live URLs may be blocked by the workspace's network allowlist: then `browser_check.py` reports the failed load. Use the user's own files (most reliable), or check the live page in the user's browser (Claude in Chrome / built-in browser) if available, and mark the rest Not run.
Only check the user's own pages and tools, or pages they may test. Never point `--click` at real send/save/submit buttons of a production system.

Snippets in `snippets/`: `release-kit.js` (visible version, stamped exports, safe storage, backup/restore, on-page messages) and `feedback-log.js` (local error log and user feedback, exported as a file; nothing sent automatically).
