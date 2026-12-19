# Audit and plan
- Brief: business goal, user, entry point, intended outcome, exact boundary, evidence available, user/device/language scope, maintenance owner. For a blank brief, propose an MVP and missing assumptions rather than pretending a site exists.
- Sample representative page types; trace primary and secondary journeys only where useful. Record page, role, state, width/input method, observed result and expected result. Use public pages or authorized input; never submit live forms just to test.
- Mark each claim observed, measured, inferred, or unknown. State date, sample or conditions when repeatability matters. Separate laboratory web timing from real-user field data, and accessibility spot checks from compliance. Compare current tools, not guess the stack by appearance.
- Diagnose process, data, implementation and measurement separately. Example: falloff at a form might reflect a confusing field, a broken validation state, or incomplete instrumentation. Choose evidence that discriminates before proposing a solution.
- Rank by consequence and confidence. P0 = verified data-loss, safety, privacy or core service interruption; P1 = main journey failure/friction; P2 = meaningful quality; P3 = polish/experiments. Unknown but consequential = verify first, not confirmed P0. Add effort S/M/L with assumptions, owner, blocked-by, success and guardrail.
- Give up to three ideas, each with target user, failure it resolves, smallest useful prototype, metric/denominator, guardrail, and reason not to build. Measure usability with completion, elapsed time, error or rework; measure conversion only with a legitimate consent-compatible baseline.
- For platform questions, compare two to three credible options with official links and checked dates. Show hosting/DNS, portability, maintenance, language support, budget and privacy implications. Mark current prices/features unverified if unavailable. Recommend a default and a fallback.

## Audit scope (site-audit)
- Start from the primary user, the intended outcome, and the page or workflow where progress stops.
- Record each inspected item as: public URL or authorized file reference · viewport · user role · observed state.
- Test normal use, empty / loading / error states, mobile, keyboard, and RTL/LTR where relevant. Non-destructive interactions only: no live form submissions, no data changes.
- Dimensions (use the ones that matter): content, navigation, accessibility, mobile, performance, public SEO, analytics coverage, data reliability, operational effort, maintainability, defensive security (see defensive-review.md for what is allowed).
- **Find what is missing, not only what looks wrong:** unhandled exceptions, broken handoffs, missing confirmation or rollback, duplicate steps, missing measurement, and tasks that can be removed instead of automated.
- Sort findings into three groups: **confirmed defects** (observed), **weaknesses suggested by code or configuration** (authorized source only), and **unknowns** (need access or data). Never invent a diagnosis, missing server behavior, user counts or performance measurements.
- If the site cannot be opened, continue from supplied screenshots, docs or files and state what they cannot prove.

## Plan scope (site-improve, and the planning part of site-build-new)
- Keep / Fix / Remove or Merge / Add / Defer, each with a reason **and a dependency**.
- Compare targeted patch, same-stack redesign and rebuild only when each is credible. Default to the smallest change that moves the main metric. Name one best direction and one fallback.
- For the biggest problem: symptom vs process / data / technical cause, up to three competing explanations, and the least-cost observation or test that separates them.
- **At most three new feature ideas**, each tied to a real friction point: who benefits | problem | smallest testable version | metric | effort | risk. Then say **what not to build and why**.
- When a feature is requested without enough evidence, do not build the full feature: propose the smallest experiment that would produce the evidence, with a success metric, guardrail and stop rule.
- Tools or websites, only when asked: two or three options for the actual need (design, editing, hosting, data or automation), not one tool per category by default. Official links, checked date or "unverified". Say what stays on the existing platform and the cost and maintenance of switching.
