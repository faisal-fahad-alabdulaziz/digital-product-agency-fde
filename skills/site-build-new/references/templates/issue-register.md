# Template: Issue register (ranked findings)

Severity: Critical / High / Medium / Low. Confidence: High / Medium / Low. Effort: S / M / L (state the assumption).
Evidence must carry a label: Observed / Measured / Inferred / Not verified.

| ID | URL or file | Evidence | Observed / Measured / Inferred / Unknown | User / business impact | Severity | Confidence | Likely cause | Suggested fix | Effort | Acceptance test |
|---|---|---|---|---|---|---|---|---|---|---|
| F-01 | | | Observed | | | | (hypothesis unless proven) | | | Given … when … then … |

Security findings go in `security-finding.md` instead; everything else here.
Group the register into: **Confirmed defects** · **Weaknesses suggested by code/config** · **Unknowns (need access or data)**.
For what is *missing* (no confirmation, no rollback, no measurement, unhandled exception, removable step), log it as a finding too.

Rules:
- Rank by severity, then by impact on the primary journey.
- If evidence is weak, the "fix" is a verification step.
- Every acceptance test must be checkable by someone other than the author.
