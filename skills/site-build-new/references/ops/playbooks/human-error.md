# Learning from human error (system first, no blame)

Treat each error as information about the system. The goal is fewer repeats, not a culprit.

## Classify the error (not the person)
| Type | What happened | Typical system fix |
|---|---|---|
| **Slip** | Right intention, wrong action (scanned the next bin) | Physical/visual separation, scan confirmation, error-proofing (poka-yoke) |
| **Lapse** | Forgot a step (expiry check skipped) | Checklist built into the flow, system prompt, mandatory scan |
| **Mistake (knowledge/rule)** | Did the wrong thing believing it was right | Training, clearer SOP, job aid at point of use |
| **Workaround / violation** | Knowingly skipped a rule, often to keep up | Find why the rule is hard to follow (time, tools, targets); fix that; then reinforce |

## Questions to ask for each recurring error
- At which **process step** and under which **conditions** (peak hour, new joiner, night, zone, device, similar SKUs) does it happen?
- What made the wrong action easy and the right action hard?
- Would a different trained person in the same conditions likely make the same error? If yes, it is a system issue.
- What existing control should have caught it, and why didn't it?

## Learning loop
1. Log each error in `ops/templates/error-learning-register.md`: date, process step, error type, conditions, impact (units, minutes, orders), detection point, immediate fix. Employee ID only if needed for coaching; never published.
2. Each week, run `pareto.py` on error type and on process step (by count and by minutes/units lost).
3. Pick the top one or two, find the condition behind them (root-cause playbook), and choose an error-proofing fix before retraining.
4. Track repeats of that error type for the next 2–4 weeks. Success = repeat rate down, not "people warned".
5. Coaching for an individual goes privately through the line manager, after the system fix is considered.

## Never
Rank individuals publicly, attribute fault from AI output, or treat a warning as the corrective action on its own.
