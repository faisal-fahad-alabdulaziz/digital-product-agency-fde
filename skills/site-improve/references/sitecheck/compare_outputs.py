"""Golden test: compare a tool's output table with the expected table (from the calculators).

Usage: python3 -I compare_outputs.py EXPECTED.csv ACTUAL.csv --key "Root Cause" [--cols "Count,Percentage"]
       [--tolerance 0.01] [--ignore-case] [--out diff.json]
Numbers are compared as numbers ("37.5%", "37.50", "37.5" are equal within tolerance); text is trimmed.
Result: PASS only if every expected row exists, no unexpected rows appear, and every compared cell matches.
Run it after every change to a tool (regression test).
"""
import argparse, csv, json, re, sys

def load(p):
    with open(p, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))
    rows = [r for r in rows if any(c.strip() for c in r)]
    head = [h.strip() for h in rows[0]]
    return head, [dict(zip(head, [c.strip() for c in r])) for r in rows[1:]]

def num(v):
    s = str(v).replace(",", "").replace("%", "").replace("SAR", "").replace("ر.س", "").strip()
    try: return float(s)
    except ValueError: return None

ap = argparse.ArgumentParser()
ap.add_argument("expected"); ap.add_argument("actual"); ap.add_argument("--key", required=True)
ap.add_argument("--cols"); ap.add_argument("--tolerance", type=float, default=0.01)
ap.add_argument("--ignore-case", action="store_true"); ap.add_argument("--out")
a = ap.parse_args()
eh, E = load(a.expected); ah, A = load(a.actual)
norm = (lambda s: s.strip().lower()) if a.ignore_case else (lambda s: s.strip())
for name, head in (("expected", eh), ("actual", ah)):
    if a.key not in head: sys.exit(json.dumps({"error": f"key column {a.key!r} missing in {name}: {head}"}))
cols = [c.strip() for c in a.cols.split(",")] if a.cols else [c for c in eh if c != a.key and c in ah]
missing_cols = [c for c in cols if c not in ah]
Am = {norm(r[a.key]): r for r in A}; Em = {norm(r[a.key]): r for r in E}
diffs, missing_rows = [], []
for k, er in Em.items():
    ar = Am.get(k)
    if ar is None: missing_rows.append(er[a.key]); continue
    for c in cols:
        if c not in ar: continue
        ev, av = er.get(c, ""), ar.get(c, "")
        en, an = num(ev), num(av)
        ok = (abs(en - an) <= a.tolerance) if (en is not None and an is not None) else norm(ev) == norm(av)
        if not ok: diffs.append({"key": er[a.key], "column": c, "expected": ev, "actual": av})
extra = [r[a.key] for k, r in Am.items() if k not in Em]
passed = not (diffs or missing_rows or extra or missing_cols)
rep = {"result": "PASS" if passed else "FAIL", "compared_columns": cols, "rows_expected": len(E), "rows_actual": len(A),
       "cell_differences": diffs, "missing_rows": missing_rows, "unexpected_rows": extra, "missing_columns": missing_cols}
if a.out: json.dump(rep, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps(rep, ensure_ascii=False, indent=2))
sys.exit(0 if passed else 1)
