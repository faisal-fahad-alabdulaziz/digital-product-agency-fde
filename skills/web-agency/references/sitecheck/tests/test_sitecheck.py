"""Run: python3 -m unittest discover -s tests   (from the sitecheck folder)"""
import json, os, subprocess, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); TOOLS = os.path.dirname(HERE); F = os.path.join(HERE, "fixtures")

def run(script, *args, ok=(0,)):
    p = subprocess.run([sys.executable, "-I", os.path.join(TOOLS, script), *args], capture_output=True, text=True, cwd=TOOLS, timeout=180)
    if p.returncode not in ok: raise AssertionError(p.stderr or p.stdout)
    return json.loads(p.stdout)

class Health(unittest.TestCase):
    def test_buggy_tool_findings(self):
        d = run("html_health.py", os.path.join(F, "buggy_tool.html"))
        ids = {f["id"] for f in d["findings"]}
        for must in ("JS-EMPTY-CATCH", "HTML-VIEWPORT", "HTML-DUP-ID", "HTML-DIR", "A11Y-LABEL", "JS-CONSOLE", "MAINT-VERSION", "JS-INNERHTML"):
            self.assertIn(must, ids)
    def test_fixed_tool_clean(self):
        d = run("html_health.py", os.path.join(F, "fixed_tool.html"))
        self.assertEqual(d["findings"], [])
    def test_syntax_error_detected(self):
        with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
            f.write('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>t</title></head><body><script>function x( { return 1 }</script><p>v1.0.0</p></body></html>')
        d = run("html_health.py", f.name)
        ids = {x["id"] for x in d["findings"]}
        if "JS syntax (node not installed)" in d["not_checked"]:
            self.skipTest("node not installed")
        self.assertIn("JS-SYNTAX", ids)
    def test_version_marker_inside_markup(self):
        with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
            f.write('<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>t</title></head><body><footer>الإصدار <bdi>0.1.0</bdi></footer></body></html>')
        self.assertNotIn("MAINT-VERSION", {x["id"] for x in run("html_health.py", f.name)["findings"]})
    def test_broken_link(self):
        with tempfile.TemporaryDirectory() as t:
            p = os.path.join(t, "p.html")
            open(p, "w").write('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="x"><title>t</title></head><body><a href="missing.html">x</a><img src="logo.png" alt="logo"> v1.0.0</body></html>')
            ids = [x["id"] for x in run("html_health.py", p)["findings"]]
            self.assertEqual(ids.count("LINK-BROKEN"), 2)

class Golden(unittest.TestCase):
    def _csv(self, rows):
        f = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8"); f.write(rows); f.close(); return f.name
    def test_pass_and_fail(self):
        exp = os.path.join(F, "expected_late.csv")
        good = self._csv("Root Cause,Count\nNeeds review,1\nHRX / Vendor Inbound Operational Pressure,4\nHigh Order Volume During Peak Time,2.0\nAll Pickers Engaged with Active Orders,3\n")
        self.assertEqual(run("compare_outputs.py", exp, good, "--key", "Root Cause")["result"], "PASS")
        bad = self._csv("Root Cause,Count\nHRX / Vendor Inbound Operational Pressure,4\nHigh Order Volume During Peak Time,3\nAll Pickers Engaged with Active Orders,3\nExtra,1\n")
        d = run("compare_outputs.py", exp, bad, "--key", "Root Cause", ok=(1,))
        self.assertEqual(d["result"], "FAIL"); self.assertEqual(d["missing_rows"], ["Needs review"]); self.assertEqual(d["unexpected_rows"], ["Extra"])

class Browser(unittest.TestCase):
    def _run_tool(self, name):
        out = tempfile.NamedTemporaryFile(suffix=".csv", delete=False).name
        d = run("browser_check.py", os.path.join(F, name), "--outdir", tempfile.mkdtemp(), "--upload", "#file=" + os.path.join(F, "late_orders.csv"),
                "--click", "#run", "--extract", "#result", "--extract-csv", out)
        if d["status"] == "not run": self.skipTest(d["reason"])
        return d, out
    def test_buggy_tool_fails_golden(self):
        # Root cause of the bug: threshold uses the mean instead of the 60th percentile, and a blank hour_volume becomes 0
        d, out = self._run_tool("buggy_tool.html")
        self.assertIn(["High Order Volume During Peak Time", "3"], d["extracted"])
        self.assertEqual(run("compare_outputs.py", os.path.join(F, "expected_late.csv"), out, "--key", "Root Cause", ok=(1,))["result"], "FAIL")
    def test_fixed_tool_passes_golden(self):
        d, out = self._run_tool("fixed_tool.html")
        self.assertEqual(d["issues"], [])
        self.assertEqual(run("compare_outputs.py", os.path.join(F, "expected_late.csv"), out, "--key", "Root Cause")["result"], "PASS")

if __name__ == "__main__":
    unittest.main()
