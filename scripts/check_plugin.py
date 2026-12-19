"""Offline structure check + calculator unit tests. Not a behaviour or install test."""
from pathlib import Path
import hashlib, json, re, subprocess, sys
root = Path(__file__).resolve().parents[1]
m = json.loads((root / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
expected = {"web-agency", "site-audit", "site-improve", "site-build-new", "site-implement"}
skills = {p.parent.name for p in root.glob("skills/*/SKILL.md")}
assert m["name"] == "digital-product-agency-fde", m["name"]
assert len(m.get("description", "")) <= 500, f"plugin description is {len(m['description'])} characters; the Claude app allows at most 500"
assert skills == expected, f"skill set changed: {sorted(skills)}"
hashes = {}
for s in sorted(skills):
    d = root / "skills" / s
    t = (d / "SKILL.md").read_text(encoding="utf-8")
    fm = re.match(r"---\n(.*?)\n---\n", t, re.S)
    assert fm and re.search(rf"^name: {s}$", fm.group(1), re.M), f"{s}: frontmatter"
    for ref in set(re.findall(r"`(references/[^`]+)`", t)):
        ref = ref.split()[0]
        assert (d / ref).exists(), f"{s}: missing {ref}"
    for f in (d / "references").rglob("*"):
        if f.is_file() and "__pycache__" not in f.parts:
            hashes.setdefault(f.relative_to(d / "references").as_posix(), set()).add(hashlib.md5(f.read_bytes()).hexdigest())
drift = [k for k, v in hashes.items() if len(v) > 1]
assert not drift, f"shared reference copies differ: {drift}"
calc = root / "skills/web-agency/references/calculators"
r = subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests"], cwd=calc, capture_output=True, text=True)
assert r.returncode == 0, r.stderr[-2000:]
sc = root / "skills/web-agency/references/sitecheck"
r2 = subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests"], cwd=sc, capture_output=True, text=True)
assert r2.returncode == 0, r2.stderr[-2000:]
for p in root.glob("skills/*/SKILL.md"):
    fm = re.match(r"---\n(.*?)\n---\n", p.read_text(encoding="utf-8"), re.S).group(1)
    d = re.search(r"description: >\n((?:  .*\n?)+)", fm + "\n")
    assert len(" ".join(l.strip() for l in d.group(1).splitlines())) <= 1024, f"{p.parent.name}: description over 1024 characters"
print(f"PASS: {m['name']} {m['version']}, {len(skills)} skills, {len(hashes)} shared reference files identical in every skill, calculator tests: {r.stderr.strip().splitlines()[-1]}, site-check tests: {r2.stderr.strip().splitlines()[-1]}")
