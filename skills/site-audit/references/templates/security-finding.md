# Template: Defensive security finding (authorized source/config only)

Scope and authorization: who owns it, what was provided, what was NOT reviewed.
This is a narrow defensive review, not a penetration test or certification.

| ID | Affected component | Evidence (redacted pointer, e.g. `config/logger.js:14` → value `[REDACTED]`) | Confirmed / Suspected / Pending owner verification | Risk (data and roles affected, exposure) | Confidence | Safe remediation | Owner | Defensive regression check (synthetic data) |
|---|---|---|---|---|---|---|---|---|

If a real secret appears exposed: tell the owner to follow their incident and key-rotation process. Do not use, test or rotate it yourself, and never repeat its value.
