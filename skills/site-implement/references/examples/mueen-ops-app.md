# Optional worked example: Mueen (operations app)

Use this only as an illustration of how to treat an internal operations tool. It is not the default project.

**What it is (as the owner described it when this plugin was written; confirm against the current tool and the user's latest message, which take priority):** Mueen (مُعين) is a single-file, bilingual (Arabic/English) HTML tool used in a dark-store warehouse to analyse late orders ("Late SLAM v2") each week. A supervisor uploads exported files; the tool shows, per late order, the delay reason (technical vs operational) and the related root cause. It runs locally with file-based transfer, no hosting or cross-device sync. It has an optional assistant (Awn / عَون).

**How the plugin should approach it**
- Map it as an operations app: user role (supervisor / team leader) → trigger (weekly export) → inputs (uploaded files) → decision (root cause per order) → handoff (weekly summary to the manager) → exception (missing columns, wrong week, zero qualifying rows) → expected output (root-cause table).
- Internal tool, so skip public SEO; focus on navigation, in-tool search, upload errors, empty/error states, and RTL/LTR.
- **KPIs stay deterministic.** Filtering (for example `is_late_slam_v2 = Y`), the root-cause rules, counts and percentages are computed by code or formulas against a fixed test file with known totals. The AI assistant never produces the authoritative numbers.
- **AI is optional:** at most it drafts a plain-language explanation of the already-computed table, grounded in those numbers, with a no-AI fallback (the table and a templated sentence). Start in shadow mode; measure time saved, agreement with human review and unsupported statements separately. Faster reporting is not proof that late orders went down.
- If the tool is a local single file, AI stays out of the file itself (no keys in client code); see "AI is optional" in core-rules.md.
- Respect owner decisions: no hosting or live sync was chosen on purpose, so do not recommend moving it to a cloud platform unless a documented need appears.
- Data checks to include as acceptance tests: wrong week label, single-day file labeled weekly, zero qualifying rows, duplicate orders, missing columns; each must produce a clear message, not a silent wrong number.

## Chain to show (synthetic data only)
CSV upload → column and type validation (accepted / review / rejected counts) → filter (`is_late_slam_v2 = Y`) → deterministic root-cause rules with the percentile method stated → result table (verified numbers) → export → optional wording step that may only restate verified numbers → human review. A row with a missing reference value goes to review; it is never guessed. Report-preparation time and agreement with reviewer labels are measured separately from actual late-order reduction.
