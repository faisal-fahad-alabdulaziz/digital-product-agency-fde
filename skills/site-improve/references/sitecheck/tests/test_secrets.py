"""Pre-publish scan tests (synthetic values only)."""
import json, os, subprocess, sys, tempfile, unittest
TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def scan(d, *extra):
    p = subprocess.run([sys.executable, "-I", os.path.join(TOOLS, "secrets_scan.py"), d, *extra], capture_output=True, text=True)
    return p.returncode, json.loads(p.stdout)

def project(files):
    d = tempfile.mkdtemp()
    for name, body in files.items():
        path = os.path.join(d, name); os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "w", encoding="utf-8").write(body)
    return d

class Secrets(unittest.TestCase):
    def test_clean_site(self):
        d = project({"index.html": '<!DOCTYPE html><html lang="ar" dir="rtl"><body>مرحبا info@example.com</body></html>', "app.js": "const x = 1;"})
        code, r = scan(d)
        self.assertEqual((code, r["result"]), (0, "CLEAR"))
    def test_blocks_keys_and_env(self):
        d = project({"app.js": "const k = 'sk_live_FAKE1234567890abcd';\nconst api_key = \"abcdEFGH12345678\";",
                     ".env": "SECRET=x", "node_modules/x.js": "sk_live_IGNOREDINSIDEDEPS123"})
        code, r = scan(d)
        ids = {f["id"] for f in r["findings"]}
        self.assertEqual(code, 1); self.assertEqual(r["result"], "BLOCK")
        self.assertTrue({"SECRET-STRIPE-KEY", "SECRET-ASSIGNMENT", "FILE-CREDENTIALS"} <= ids)
        self.assertFalse(any("node_modules" in f["where"] for f in r["findings"]))
        self.assertNotIn("sk_live_FAKE1234567890abcd", json.dumps(r))      # values masked
    def test_review_personal_data_and_data_files(self):
        d = project({"data/attendance.csv": "emp,phone\nE1,0551234567\n", "about.html": "<p>ahmed.real@company.sa 1012345678</p>"})
        code, r = scan(d)
        ids = {f["id"] for f in r["findings"]}
        self.assertEqual((code, r["result"]), (0, "REVIEW"))
        self.assertTrue({"FILE-DATA", "PII-SA-MOBILE", "PII-EMAIL", "PII-NATIONAL-ID-LIKE"} <= ids)
    def test_allow_list(self):
        d = project({"contact.html": "<a href='mailto:hello@mybakery.sa'>hello@mybakery.sa</a>"})
        self.assertEqual(scan(d, "--allow", "hello@mybakery.sa")[1]["result"], "CLEAR")

if __name__ == "__main__":
    unittest.main()
