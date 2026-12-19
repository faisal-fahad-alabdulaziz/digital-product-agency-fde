"""Inventory variance and loss bridging (deterministic).

Usage: python3 inventory_reconcile.py FILE --sku sku --expected expected_qty --counted counted_qty
       [--config configs/bridges.example.json] [--existing-bridge bridge] [--out rows.csv]
Variance = counted - expected (negative = loss). An existing bridge in the file is kept by
default; it changes only through --changes with a reason and an approver (see below). Config rules (first match wins) propose bridges for the rest:
  zone_change   {"from_col","to_col","zone_regex","groups":[[...],[...]],"label"}  zones in different groups
  same_zone     {"from_col","to_col","zone_regex","zones":[...],"label","suggested":true}
  field_regex   {"col","pattern","label"}
Rules marked "suggested": true are proposals for a person to confirm, not certain bridges.
Anything left is "Unbridged" with its variance, for investigation.

Everything is changeable, with a record:
  --review-existing   also run the rules on rows that already have a bridge and list every row
                      where the rule disagrees (a "challenge" to review; nothing changes by itself)
  --changes FILE      apply approved changes: CSV with columns sku, new_bridge, reason, approved_by.
                      A change without reason or approved_by is not applied and is listed.
                      Applied changes appear in change_log (old -> new, reason, approved_by).
"""
import argparse
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from ops_lib import read_table, require_columns, to_num, blank, regex_group, emit, load_config
import re

ap = argparse.ArgumentParser()
ap.add_argument("file"); ap.add_argument("--sheet")
ap.add_argument("--sku", required=True); ap.add_argument("--expected", required=True); ap.add_argument("--counted", required=True)
ap.add_argument("--existing-bridge"); ap.add_argument("--config"); ap.add_argument("--out")
ap.add_argument("--review-existing", action="store_true"); ap.add_argument("--changes"); ap.add_argument("--log-out", help="append applied changes to this CSV change log")
a = ap.parse_args()
cfg = load_config(a.config, {"rules": []})
rows = read_table(a.file, a.sheet)
require_columns(rows, [a.sku, a.expected, a.counted] + ([a.existing_bridge] if a.existing_bridge else []))
changes, rejected_changes = {}, []
if a.changes:
    for c in read_table(a.changes):
        if blank(c.get("sku")) or blank(c.get("new_bridge")) or blank(c.get("reason")) or blank(c.get("approved_by")):
            rejected_changes.append({**c, "why": "needs sku, new_bridge, reason and approved_by"})
        else:
            changes[str(c["sku"]).strip()] = c
def rule_bridge(r):
    for rule in cfg.get("rules", []):
        t = rule["type"]; lab = None
        if t in ("zone_change", "same_zone"):
            zf, zt = regex_group(rule["zone_regex"], r.get(rule["from_col"])), regex_group(rule["zone_regex"], r.get(rule["to_col"]))
            if zf is None or zt is None: continue
            if t == "zone_change":
                gi = lambda z: next((i for i, grp in enumerate(rule["groups"]) if z in grp), None)
                if gi(zf) is not None and gi(zt) is not None and gi(zf) != gi(zt): lab = rule["label"]
            elif zf == zt and zf in rule["zones"]:
                lab = rule["label"]
        elif t == "field_regex":
            if not blank(r.get(rule["col"])) and re.search(rule["pattern"], str(r.get(rule["col"]))): lab = rule["label"]
        if lab:
            return lab, ("suggested (confirm)" if rule.get("suggested") else "rule")
    return None, None
challenges, change_log, not_checkable = [], [], []
out = []; S = {"rows": 0, "review": 0, "loss_units": 0.0, "gain_units": 0.0, "net_units": 0.0, "by_bridge": {}}
def add(label, var, kind):
    b = S["by_bridge"].setdefault(label, {"rows": 0, "loss_units": 0.0, "gain_units": 0.0, "net_units": 0.0, "kind": kind})
    if kind not in b["kind"].split(" + "): b["kind"] += " + " + kind
    b["rows"] += 1; b["net_units"] += var
    if var < 0: b["loss_units"] += -var
    else: b["gain_units"] += var
for r in rows:
    e, c = to_num(r.get(a.expected)), to_num(r.get(a.counted))
    if e is None or c is None or blank(r.get(a.sku)):
        S["review"] += 1; out.append({**r, "status": "review", "reason": "missing sku or quantity"}); continue
    var = c - e; S["rows"] += 1; S["net_units"] += var
    if var < 0: S["loss_units"] += -var
    elif var > 0: S["gain_units"] += var
    if var == 0:
        out.append({**r, "variance": 0, "result_bridge": "", "bridge_kind": "no variance"}); continue
    sku = str(r.get(a.sku)).strip()
    existing = str(r.get(a.existing_bridge)).strip() if a.existing_bridge and not blank(r.get(a.existing_bridge)) else None
    rlab, rkind = rule_bridge(r)
    if existing and a.review_existing:
        if rlab and rlab != existing:
            challenges.append({"sku": sku, "existing_bridge": existing, "rule_says": rlab, "rule_kind": rkind, "variance": var})
        elif not rlab:
            not_checkable.append({"sku": sku, "existing_bridge": existing, "variance": var,
                                  "note": "no rule covers this row; check against source evidence (shorts report, CCTV, transfer log)"})
    if sku in changes:
        c = changes.pop(sku); old = existing or rlab or "Unbridged"
        lab, kind = str(c["new_bridge"]).strip(), "changed (approved)"
        change_log.append({"sku": sku, "old": old, "new": lab, "reason": c["reason"], "approved_by": c["approved_by"]})
    elif existing:
        lab, kind = existing, "existing (kept)"
    elif rlab:
        lab, kind = rlab, rkind
    else:
        lab, kind = "Unbridged", "investigate"
    add(lab, var, kind)
    out.append({**r, "variance": var, "result_bridge": lab, "bridge_kind": kind})
for k in ("loss_units", "gain_units", "net_units"): S[k] = round(S[k], 3)
for b in S["by_bridge"].values():
    for k in ("loss_units", "gain_units", "net_units"): b[k] = round(b[k], 3)
S["challenges_to_existing"] = challenges if a.review_existing else "not requested (use --review-existing)"
S["existing_not_checkable_by_rules"] = not_checkable if a.review_existing else "not requested"
S["change_log"] = change_log
if a.log_out and change_log:
    import csv, os, datetime as _dt
    new = not os.path.exists(a.log_out)
    with open(a.log_out, "a", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=["date", "file", "sku", "old", "new", "reason", "approved_by"])
        if new: w.writeheader()
        for c in change_log: w.writerow({"date": _dt.date.today().isoformat(), "file": a.file, **c})
    S["change_log_file"] = a.log_out
S["changes_not_applied"] = rejected_changes + [{**c, "why": "sku not found or no variance"} for c in changes.values()]
S["definition"] = f"variance = {a.counted} - {a.expected}; negative = loss"
S["note"] = "Row output keeps the original columns untouched and adds result_bridge + bridge_kind. Existing bridges stay unless an approved change says otherwise (see change_log); use --review-existing to challenge them. 'suggested (confirm)' needs a person. 'Unbridged' needs investigation."
emit(S, out, a.out)
