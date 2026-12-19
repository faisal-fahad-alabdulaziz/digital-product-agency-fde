"""Pre-publish scan: secrets, personal data and data files that must not go into a public repo or site.

Usage: python3 -I secrets_scan.py PROJECT_DIR [--out report.json] [--allow "pattern,..."]
Exit code 0 = nothing blocking, 1 = blocking findings (do not push or deploy until resolved).

Blocking (Critical/High):
  - private keys, cloud/API tokens and keys (AWS, Google, GitHub, Slack, Stripe, OpenAI/Anthropic-style, generic "secret=" / "api_key=" assignments)
  - .env files and credential files present in the folder
  - service-role / secret keys for backends (for example Supabase service_role)
Review (Medium):
  - e-mail addresses, Saudi mobile numbers, 10-digit national-ID-like numbers, IBAN-like strings
  - data files (csv, xlsx, xls, json > 200 KB, db, sqlite) that may hold real company or personal data
Values are masked in the report; nothing is sent anywhere. Findings are evidence for a person to confirm.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

SKIP_DIRS = {".git", "node_modules", ".next", "dist", "build", ".vercel", "__pycache__", ".venv", "venv"}
TEXT_EXT = {".html", ".htm", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".css", ".json", ".md", ".txt", ".yml",
            ".yaml", ".toml", ".env", ".ini", ".cfg", ".py", ".sh", ".xml", ".svg", ".vue", ".svelte", ".csv", ""}
DATA_EXT = {".csv", ".xlsx", ".xls", ".xlsm", ".db", ".sqlite", ".sqlite3", ".parquet"}
CRED_FILES = re.compile(r"(^|/)(\.env(\..+)?|.*credentials.*\.json|service[-_]account.*\.json|id_rsa|id_ed25519|.*\.pem|.*\.p12|.*\.pfx|\.npmrc|\.pypirc)$", re.I)

SECRET_PATTERNS = [
    ("SECRET-PRIVATE-KEY", "Critical", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----")),
    ("SECRET-AWS-KEY", "Critical", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("SECRET-GOOGLE-KEY", "High", re.compile(r"\bAIza[0-9A-Za-z\-_]{35}\b")),
    ("SECRET-GITHUB-TOKEN", "Critical", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36,}\b|\bgithub_pat_[A-Za-z0-9_]{40,}\b")),
    ("SECRET-SLACK-TOKEN", "Critical", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}\b")),
    ("SECRET-STRIPE-KEY", "Critical", re.compile(r"\b(?:sk|rk)_(?:live|test)_[A-Za-z0-9]{10,}\b")),
    ("SECRET-AI-KEY", "Critical", re.compile(r"\bsk-(?:ant-|proj-)?[A-Za-z0-9_\-]{20,}\b")),
    ("SECRET-JWT-SERVICE", "Critical", re.compile(r"service_role", re.I)),
    ("SECRET-ASSIGNMENT", "High", re.compile(r"""(?i)\b(?:api[_-]?key|secret|token|passwd|password|client[_-]?secret|access[_-]?key)\b\s*[:=]\s*['"]([^'"\s]{8,})['"]""")),
]
PII_PATTERNS = [
    ("PII-EMAIL", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")),
    ("PII-SA-MOBILE", re.compile(r"(?<!\d)(?:\+?966|00966|0)5\d{8}(?!\d)")),
    ("PII-NATIONAL-ID-LIKE", re.compile(r"(?<!\d)[12]\d{9}(?!\d)")),
    ("PII-IBAN-LIKE", re.compile(r"\bSA\d{2}[0-9A-Z]{18}\b")),
]
SAFE_EMAIL = re.compile(r"@(example\.(com|org|net)|test\.com|domain\.com|email\.com)$", re.I)


def mask(s: str) -> str:
    s = s.strip()
    return s if len(s) <= 6 else s[:3] + "…" + s[-2:]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--out")
    ap.add_argument("--allow", default="", help="comma-separated substrings to ignore (for example a public contact e-mail)")
    a = ap.parse_args()
    allow = [x.strip() for x in a.allow.split(",") if x.strip()]
    root = os.path.abspath(a.project)
    F = []
    files = 0
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP_DIRS]
        for fn in fns:
            path = os.path.join(dp, fn)
            rel = os.path.relpath(path, root)
            files += 1
            ext = os.path.splitext(fn)[1].lower()
            size = os.path.getsize(path)
            if CRED_FILES.search(rel.replace(os.sep, "/")):
                F.append({"id": "FILE-CREDENTIALS", "severity": "Critical", "where": rel, "evidence": "credentials/environment file in the project",
                          "fix": "Remove it from the folder and from git history; keep secrets in the hosting platform's environment variables."})
            if ext in DATA_EXT or (ext == ".json" and size > 200_000):
                F.append({"id": "FILE-DATA", "severity": "Medium", "where": rel, "evidence": f"data file ({round(size / 1024, 1)} KB)",
                          "fix": "Do not publish real company or personal data; use a synthetic sample or keep data out of the repo (.gitignore)."})
            if ext not in TEXT_EXT or size > 5_000_000:
                continue
            try:
                text = open(path, encoding="utf-8", errors="ignore").read()
            except OSError:
                continue
            for i, line in enumerate(text.splitlines(), start=1):
                if any(x in line for x in allow):
                    continue
                for fid, sev, rx in SECRET_PATTERNS:
                    m = rx.search(line)
                    if m:
                        val = m.group(1) if m.groups() else m.group(0)
                        F.append({"id": fid, "severity": sev, "where": f"{rel}:{i}", "evidence": mask(val),
                                  "fix": "Remove the secret, rotate it with its provider (it must be treated as leaked if it was ever pushed), and load it server-side from environment variables."})
                for fid, rx in PII_PATTERNS:
                    for m in rx.finditer(line):
                        v = m.group(0)
                        if fid == "PII-EMAIL" and SAFE_EMAIL.search(v):
                            continue
                        F.append({"id": fid, "severity": "Medium", "where": f"{rel}:{i}", "evidence": mask(v),
                                  "fix": "Confirm it is meant to be public (for example a business contact); otherwise remove or replace with synthetic data."})
    order = {"Critical": 0, "High": 1, "Medium": 2}
    F.sort(key=lambda f: (order[f["severity"]], f["where"]))
    blocking = [f for f in F if f["severity"] in ("Critical", "High")]
    rep = {"project": root, "files_scanned": files, "result": "BLOCK" if blocking else ("REVIEW" if F else "CLEAR"),
           "counts": {k: sum(1 for f in F if f["severity"] == k) for k in order}, "findings": F[:500],
           "note": "BLOCK = do not push or deploy. REVIEW = a person confirms each item is meant to be public. Values are masked."}
    if a.out:
        json.dump(rep, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(json.dumps(rep, ensure_ascii=False, indent=2))
    sys.exit(1 if blocking else 0)


if __name__ == "__main__":
    main()
