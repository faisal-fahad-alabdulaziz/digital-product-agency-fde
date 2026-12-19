# Template: Report skeleton (section 9 of the master prompt)

For full engagements. Narrow requests get only the relevant sections (see "Answer size" in core-rules.md). Operations problems use the six-part order in `fde-operations-prompt-ar.md`. Drop a section when irrelevant and say so in one line.

1. **Executive verdict:** what the site does, who it serves, the biggest opportunity, recommended direction, in plain words.
2. **Inspection coverage:** what was inspected; what could not be verified.
3. **Site and task map:** pages, jobs, main journey or workflow. (site-task-map.md)
4. **Ranked findings:** evidence, impact, fix, acceptance test (issue-register.md), followed by the root-cause diagnosis of the top problems as a sub-section.
5. **Keep / Fix / Remove / Add / Defer:** decisions and why. (decisions-kfrad.md)
6. **Target experience:** proposed page structure or revised workflow, key copy/interaction changes, priority mobile/RTL requirements.
7. **Platform shortlist:** official sources, trade-offs, recommended choice, first steps. (platform-comparison.md) Only when hosting/building/tools are in question.
8. **AI decision and workflow:** only if relevant; otherwise the simpler alternative and why it wins.
9. **Action plan, verification and hand-over:** next three actions, then phased backlog (P0 → P1 → P2 → P3/later), owners, tests, rollback. (acceptance-tests.md) In **Audit** mode: next three actions plus a short P0/P1/P2 backlog; each finding's acceptance test already sits in section 4, and the full step register with rollback is optional. In **Implementation** mode it is required.
10. **Assumptions and owner decisions:** only items that could materially change the outcome.

Keep the summary short and the body detailed and actionable. Prefer page-specific advice to generic checklists. Say exactly what to keep, exactly what to change, and what evidence would show the change worked.
