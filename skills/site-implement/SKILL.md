---
name: site-implement
description: >
  This skill should be used when the user explicitly authorizes changes to a website or web app
  within a stated scope: "make these changes", "implement the fixes", "edit the repo", "build the MVP",
  "fix the contact form in this code", "نفّذ التعديلات", "عدّل الكود". It works in a safe workspace
  (copy, branch, preview or staging), tests, and hands over. It never publishes, changes DNS, deletes
  real data, buys subscriptions or contacts anyone unless the user asks for that action.
  Publishes sites when asked: GitHub, then Vercel or Cloudflare Pages chosen by use, then live verification
  ("publish", "deploy", "give me a link", "انشر الموقع").
metadata:
  version: "0.6.1"
---

# Implementation workflow

Read `references/core-rules.md` first. Authorization is **level 1: edit in a safe workspace, within the named scope only**. Publishing and production changes are **level 2** and need a separate, explicit approval after verification.

## Hand-over-only requests
When asked for release readiness or a hand-over with no edits, skip the gate and go to steps 5–6: fill the release gate honestly (Pass / Fail / Not run) and never call a release safe while backup restore is untested.

## Gate before any edit
Confirm all three, from the conversation:
1. **Scope** — which files/pages/journey may change.
2. **Access** — the repository, files or editor are actually available here.
3. **Safe workspace** — a copy, branch, preview or staging. If none exists, create a copy/branch first.

If any is missing, do not edit: deliver the change as working files or exact step-by-step instructions, and state what is needed to proceed. Never request passwords, keys or tokens in chat; direct the user to set them in environment variables or the hosting dashboard themselves.

## Steps
0. Read `references/playbooks/build-and-operate.md`. Classify the work as **patch existing**, **upgrade existing** or **build new**, and say which. List likely regressions and the rollback point before the first edit. For upgrades, review breaking changes first.
1. **Inspect first.** Read the current project and any instructions (README, contributing notes, config). Preserve existing behavior, content, URLs and brand decisions unless a change is justified. Save a baseline or work on a branch/copy. Avoid unrelated rewrites.
2. **Start from evidence.** Implement the smallest change that addresses the documented finding(s); if there is no audit, do a focused one on the journey in scope.
3. **Build or fix one complete journey** on the preview/staging/copy. Provide working code or files, or exact steps where direct editing is impossible. No placeholders presented as finished features.
4. **Verify** with `references/templates/acceptance-tests.md`: normal use, invalid input, recoverable failure, mobile, keyboard; Arabic RTL and English LTR when relevant. With data: blank fields, duplicates, wrong types, persistence across devices where required, and role permissions, using safe test accounts and test data only. For calculations/KPIs: a fixed dataset with known expected results; AI never produces authoritative numbers.
5. **Keep deployment separate.** Write the explicit publish steps, prerequisites, backups, DNS/redirect risks and rollback plan. If the user has not asked to publish, stop there and ask, naming the exact action and target. If they already asked to publish, follow Publish mode below.
6. **Hand over:** change log, test outcomes labeled Pass / Fail / Not run, the release gate and operating notes from `references/templates/acceptance-tests.md` (where to edit content, how to run/preview, test, back up and restore, when to roll back, what the owner manages alone vs what needs an administrator), unresolved items. Preview passing and restore tested are separate statuses. Status words: Planned, Implemented, Verified, Live — only when supported.

## Publish mode
When the user asks to publish, deploy, put online or get a link: follow `references/playbooks/publish-website.md`. In short: public-safety check (no real data, private repo by default, platform terms checked or "not verified") → build and test locally (health scan, browser check, golden test) → `references/sitecheck/secrets_scan.py` must not BLOCK → confirm repo name, visibility and platform once → clean publish folder → GitHub via the official connection → platform chosen by use (Vercel Hobby only for personal/non-commercial sites; business or company sites: Cloudflare Pages, a paid plan, or the company platform) → deploy and wait, fixing from the log on failure → open the live link and verify phone and desktop → hand over with `references/templates/publish-record.md` (live link, repo link, summary, checks, update and rollback). Stop at any sign-in or permission step and tell the user exactly what to do; never ask for passwords, keys or tokens; never call it published before verifying the live link.

## Modes inside implementation
- **Site doctor (fix)**: follow `references/playbooks/site-doctor.md` steps 6–9: smallest fix on a copy that removes the confirmed cause, golden test with `references/sitecheck/compare_outputs.py` (PASS required), re-run the health scan and browser check (no new issues), add the failing input as a regression case, release with `references/templates/release-kit.md`, update `references/templates/project-memory.md`.
- **Every tool release**: visible version, stamped exports, safe storage and backup/restore (`references/sitecheck/snippets/release-kit.js`); optional local error log and feedback (`references/sitecheck/snippets/feedback-log.js`); user guide in Arabic and English (`references/templates/user-guide.md`).
- **Operations tool**: each release follows the next-version plan from `references/playbooks/sustain-and-evolve.md` (tests re-run, release note, change log). Reuse the calculator logic and configs from `references/calculators/`; acceptance = same numbers as the calculator on the test file; rules kept in an editable config with a change log (`references/ops/change-control.md`).
- **Architecture reconstruction** before a non-trivial fix in owner-provided source: `references/playbooks/architecture.md` + `references/templates/architecture-map.md`; add a migration note if the change crosses a contract.
- **Security fix** in owner-provided source: `references/playbooks/defensive-review.md`; a small patch plus assertions on synthetic data; never test against a live system.
- **Visual / typography change**: `references/playbooks/design-system.md`; verify at realistic widths with real Arabic and English content.

## AI features (only if in scope)
Follow section 7 of `references/master-prompt.md`: approved source → validation → deterministic logic → optional AI step → output checks → human review → destination → monitoring. Keys stay server-side, never in client code. Structured output with an allowlisted schema; missing/conflicting records go to review; outage or unsupported claims fall back to deterministic output. Internal tools start in shadow mode.
