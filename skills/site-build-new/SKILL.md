---
name: site-build-new
description: >
  This skill should be used when the user wants a new website or web app that does not exist yet:
  "build me a website", "I need a site for my business", "create a web app for", "plan a new site",
  "what platform should I use for my new site", "ابني لي موقع", "أبغى موقع لمشروعي". It defines users,
  journeys, essential content and an MVP before choosing a platform, and builds only when the user
  authorizes it.
metadata:
  version: "0.6.1"
---

# Build New workflow

Read `references/core-rules.md` first. Platform choice comes **after** users, journeys, content and MVP are defined.

Planning steps follow `references/playbooks/audit-and-plan.md`; infrastructure choice follows the blank-project and decision-record parts of `references/playbooks/architecture.md`; visual and type decisions follow `references/playbooks/design-system.md`; building follows `references/playbooks/build-and-operate.md` ("build new").

When the brief comes from an operations problem, follow `references/playbooks/ops-site-builder.md` first: tie the tool to the root cause, decide the solution type (standalone HTML, free hosting, company Microsoft 365, Google, low-code, backend, IT), recommend one platform and a fallback with verified costs and frank limits, and offer a teach-the-build plan. Plan new tools to ship with the release kit, a golden test file, a project memory file, an error/feedback log and a bilingual user guide (`references/playbooks/site-doctor.md`, `references/templates/release-kit.md`, `references/templates/project-memory.md`, `references/templates/user-guide.md`). Then use the tool spec (`references/ops/templates/tool-spec.md`): the tool must reproduce the calculator's results on the synthetic test file, and its rules stay editable by the owner (config, not hard-coded).

## Build and publish
If the user asks to build and publish (or "build it and give me a link"), plan here, build with `site-implement`, then publish with `references/playbooks/publish-website.md`. Default to Arabic RTL and mobile-first unless the user asks otherwise.

## Steps

1. **Frame the product.** Owner, audience, business goal, primary action, secondary actions, constraints (budget, deadline, languages and direction, device mix, integrations, hosting, who will maintain it). Ask at most three high-impact questions; propose sensible working assumptions for the rest and label them.
2. **Users and jobs.** For each audience: the task they come to do, what they need to see to trust it, and the primary action. For internal tools, the role → trigger → inputs → decision → handoff → exception → output chain.
3. **Journeys.** Write the main journey step by step, including empty, error, loading, success and confirmation states.
4. **Essential content and information architecture.** Minimal page list (or screen list) with each page's job, using `references/templates/site-task-map.md` as the planning table. Note which content the owner must supply (real photos, prices, licences, contact details) — never invent business facts, reviews or testimonials.
5. **MVP.** Smallest version that completes the main journey end to end. Everything else goes to Add/Defer in `references/templates/decisions-kfrad.md`, each Add with a user story and smallest useful version.
6. **Solution classes.** Process/UX, rules and conventional automation, AI only where it clearly helps (section 7 of `references/master-prompt.md`), always with a no-AI fallback.
7. **Platforms.** Two or three credible options per needed job with `references/templates/platform-comparison.md`; check official docs and pricing and date the check, or write "pricing and features not verified". Weigh RTL support, editor experience for whoever maintains it, ownership/export, backups and lock-in. Pick one and give a fallback.
8. **Plan.** Step register and acceptance tests from `references/templates/acceptance-tests.md`, P0 → P1 → P2 → later, S/M/L effort with assumptions.
9. **Build only if authorized.** If the user explicitly asks to build and gives scope, switch to the `site-implement` workflow for the MVP on a preview/copy. Otherwise deliver the plan.
10. **Report** with `references/templates/answer-format.md` (sections 2 and 4 become "inputs reviewed" and "risks and open questions" when there is no existing site).

## Arabic-first sites
Design RTL as the primary direction, not a mirror added later: layout, navigation order, icons, forms, numerals choice, mixed-direction strings, font pairing, and an English LTR version only if the audience needs it.
