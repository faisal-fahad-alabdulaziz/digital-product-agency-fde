# Finding the real root cause

A root cause is **real** only when all four hold:
1. **Evidence:** data or observation links it to the problem (not opinion).
2. **Mechanism:** a clear chain explains how it produces the symptom.
3. **Controllable:** the organisation can change it (a process, rule, layout, system, staffing or training condition), not "the picker was careless".
4. **Counterfactual test:** removing or reducing it reduces the problem, shown or testable in a small pilot.

## Method
1. **Define the symptom precisely** with a KPI card (unit, numerator, denominator, period, filters). Compute it.
2. **Slice before explaining** using the calculators: by hour, shift, day of week, zone/temperature, order size, SKU/vendor, process step, device. Use `pareto.py` to find the few categories that carry most of the problem.
3. **Generate candidates** across categories: Method (process/SOP) · Machine (PDA, scanners, WMS) · Material (inbound, totes, packaging) · Manpower (staffing, skills, schedule) · Measurement (definitions, data) · Environment (layout, temperature, peak timing). 5 Whys generates questions here.
4. **Keep up to three competing hypotheses.** For each: what supports it, what would disprove it, the cheapest test that separates it from the others (a slice of data, a one-shift observation, a timestamp comparison, a CCTV check by the line manager).
5. **Run or propose the discriminating test.** Call a cause Confirmed only after it.
6. **Separate contributing factors from the root cause**, and the trigger (what happened today) from the condition (what lets it keep happening).
7. **Containment now, durable fix next:** a short-term action to stop the bleeding, then the systemic fix.
8. **Verify after the fix:** same KPI, comparable period/volume mix, plus a guardrail KPI.

## Warning signs of a fake root cause
- It names a person or "human error" and stops there.
- It is the last event before the failure rather than the condition that allowed it.
- It would not reduce the problem if fixed.
- It came from the reporting tool's category list without checking the data behind it.
- It was decided before the data was sliced.
