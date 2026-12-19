# Synthetic example: a dark-store week (illustration only, no real data)

**Input:** late-order export (`calculators/tests/data/late_orders.csv`), supervisor note: "late orders keep happening, I think night shift pickers are slow."

**How the workflow handles it**
1. Validate: 12 rows, 3 distinct days (labelled weekly: flag), 1 row with blank `hour_volume` → review.
2. Compute with `late_root_cause.py` and the example config: 10 eligible late orders → 4 inbound-window, 2 high-volume, 3 all-pickers-engaged, 1 needs review; P60 = 50.8 (linear). 22:00 counted as night, 08:00 as day (owner decision).
3. The "night pickers are slow" claim is a hypothesis about people; reframe to conditions: 4 of 10 late orders fall in the inbound window. Cheapest test: compare picklist creation vs receiving start times for those nights.
4. Containment: move one receiving task out of the 22:00–02:00 window for 5 nights in shadow comparison. Durable fix depends on the test.
5. If the team wants this weekly without manual work → tool spec and `site-build-new` for a local HTML tool that reproduces the calculator's 4 / 2 / 3 / 1 on this test file.
