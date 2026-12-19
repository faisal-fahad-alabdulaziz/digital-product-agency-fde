# Synthetic example: operations report workflow
## Input
Staff manually summarize an exceptions CSV. Repeated categories and missing timestamp fields cause rework. The official exception rate needs an eligible-order denominator, but the exception export contains only exception rows. No permission for external AI or live writes.

## Example result
Keep the export and the supervisor approval step. Add local, deterministic validation with explicit accepted/review/rejected counts. Mark the rate unavailable without the denominator. Do not use AI to guess timestamps or root causes. Optional model-free templates can summarize counts immediately; optional AI wording later may use approved aggregates only.

Prototype in shadow mode with the same synthetic cases. Compare report preparation time and agreement with reviewer labels separately from actual improvement in on-time fulfillment. Reject any summary with an unsupported count or causal claim. A real deployment and actual usage improvement are not implied by this example.
