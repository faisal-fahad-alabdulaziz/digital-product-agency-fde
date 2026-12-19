"""Static health check for an HTML page or single-file web tool (read-only).

Usage: python3 -I html_health.py PAGE.html [--site-root DIR] [--out report.json]

Checks (each finding has id, severity, location, evidence, fix):
  structure    doctype, <html lang>, dir for Arabic content, charset, viewport, title
  accessibility  img without alt, form controls without a label, buttons without text, duplicate ids, heading order
  links        local href/src targets that do not exist (relative to the file or --site-root)
  javascript   syntax errors (node --check, if node exists), empty catch blocks, eval/new Function,
               innerHTML with variables, document.write, console.log left in, TODO/FIXME,
               localStorage use without try/catch, alert/confirm/prompt
  maintainability  file size, hard-coded numeric thresholds in comparisons, missing visible version marker
Nothing is executed except `node --check` (syntax only). Findings are evidence for a person, not verdicts.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from html.parser import HTMLParser

ARABIC = re.compile(r"[\u0600-\u06FF]")
LABELLED_TYPES = {"text", "number", "email", "tel", "date", "datetime-local", "time", "password", "search", "url", "file", "checkbox", "radio", "range", "month", "week", "color", ""}


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.doctype = False
        self.html_attrs = {}
        self.meta = []
        self.title = ""
        self._in_title = False
        self.imgs = []
        self.controls = []
        self.labels_for = set()
        self._label_depth = 0
        self.buttons = []
        self._btn = None
        self.ids = {}
        self.headings = []
        self.links = []
        self.scripts = []          # (line, inline_text, src)
        self._script = None
        self.text_arabic = False
        self.aria_labelled = set()

    def handle_decl(self, decl):
        if decl.lower().startswith("doctype"):
            self.doctype = True

    def handle_starttag(self, tag, attrs):
        a = {k: (v or "") for k, v in attrs}
        line = self.getpos()[0]
        if "id" in a and a["id"]:
            self.ids.setdefault(a["id"], []).append(line)
        if tag == "html":
            self.html_attrs = a
        elif tag == "meta":
            self.meta.append(a)
        elif tag == "title":
            self._in_title = True
        elif tag == "img":
            self.imgs.append((line, a))
        elif tag in ("input", "select", "textarea"):
            if tag == "input" and a.get("type", "").lower() in ("hidden", "submit", "button", "reset", "image"):
                pass
            else:
                self.controls.append((line, tag, a, self._label_depth > 0))
        elif tag == "label":
            self._label_depth += 1
            if a.get("for"):
                self.labels_for.add(a["for"])
        elif tag == "button":
            self._btn = [line, a, ""]
        elif re.fullmatch(r"h[1-6]", tag):
            self.headings.append((line, int(tag[1])))
        elif tag in ("a", "link") and a.get("href"):
            self.links.append((line, tag, a["href"]))
        elif tag in ("img", "script", "iframe", "source") and a.get("src"):
            self.links.append((line, tag, a["src"]))
        if tag == "script":
            self._script = [line, "", a.get("src", "")]
        if tag == "img" and a.get("src"):
            self.links.append((line, "img", a["src"]))

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        elif tag == "label":
            self._label_depth = max(0, self._label_depth - 1)
        elif tag == "button" and self._btn:
            self.buttons.append(tuple(self._btn))
            self._btn = None
        elif tag == "script" and self._script:
            self.scripts.append(tuple(self._script))
            self._script = None

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        if self._btn is not None:
            self._btn[2] += data
        if self._script is not None:
            self._script[1] += data
        elif ARABIC.search(data):
            self.text_arabic = True


def finding(fid, sev, where, evidence, fix):
    return {"id": fid, "severity": sev, "where": where, "evidence": evidence, "fix": fix}


def js_checks(code: str, base_line: int, label: str):
    out = []
    lines = code.splitlines()
    def at(i):
        return f"{label} line ~{base_line + i}"
    try_depth_lines = [i for i, l in enumerate(lines) if re.search(r"\btry\s*\{", l)]
    for i, l in enumerate(lines):
        s = l.strip()
        if re.search(r"catch\s*(\([^)]*\))?\s*\{\s*(//[^\n]*)?\}?\s*$", s) and (s.endswith("{}") or re.search(r"\{\s*\}", s) or (i + 1 < len(lines) and lines[i + 1].strip() in ("}", "// TODO handle", "//TODO"))):
            out.append(finding("JS-EMPTY-CATCH", "High", at(i), s[:120],
                               "Never swallow errors: show the user a clear message and keep the row in a review list."))
        if re.search(r"\beval\s*\(|new\s+Function\s*\(", s):
            out.append(finding("JS-EVAL", "High", at(i), s[:120], "Remove eval/new Function; parse data explicitly."))
        if re.search(r"\.innerHTML\s*[+]?=\s*[^'\"`;]*[a-zA-Z_$][\w$]*", s) and not re.search(r"\.innerHTML\s*=\s*(['\"`])[^$]*\1\s*;?$", s):
            out.append(finding("JS-INNERHTML", "Medium", at(i), s[:120],
                               "Building HTML from data can break the page or inject markup; use textContent or escape values."))
        if "document.write" in s:
            out.append(finding("JS-DOCWRITE", "Low", at(i), s[:120], "Replace document.write with DOM methods."))
        if re.search(r"console\.(log|debug)\(", s):
            out.append(finding("JS-CONSOLE", "Low", at(i), s[:120], "Remove debug logging before release."))
        if re.search(r"\b(TODO|FIXME|HACK|XXX)\b", s):
            out.append(finding("JS-TODO", "Medium", at(i), s[:120], "Resolve or log as a known issue in the project memory file."))
        if re.search(r"\b(alert|confirm|prompt)\s*\(", s):
            out.append(finding("JS-DIALOG", "Low", at(i), s[:120], "Prefer an on-page message; dialogs block the page."))
        m = re.search(r"(?:[<>]=?|===?)\s*(\d{2,}(?:\.\d+)?)\b", s)
        if m and not re.search(r"(length|index|i\s*[<>]|\.size|status|code|charCode|keyCode|0x)", s):
            out.append(finding("JS-HARDCODED-RULE", "Medium", at(i), s[:120],
                               f"Number {m.group(1)} is fixed in code; if it is a business rule or threshold, move it to an editable config with a change log."))
        if "localStorage" in s and not try_depth_lines:
            out.append(finding("JS-STORAGE", "Medium", at(i), s[:120],
                               "localStorage is per browser and can be cleared or blocked: wrap in try/catch, offer export/backup, and do not use it for shared data."))
    return out


def node_syntax(code: str, label: str, base_line: int):
    node = shutil.which("node")
    if not node:
        return None
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
        f.write(code)
        path = f.name
    try:
        p = subprocess.run([node, "--check", path], capture_output=True, text=True, timeout=30)
    finally:
        os.unlink(path)
    if p.returncode == 0:
        return []
    msg = p.stderr.strip().splitlines()
    m = re.search(r":(\d+)", p.stderr)
    where = f"{label} line ~{base_line + int(m.group(1)) - 1}" if m else label
    detail = next((l for l in msg if "Error" in l), msg[-1] if msg else "syntax error")
    return [finding("JS-SYNTAX", "Critical", where, detail[:200], "Fix the syntax error: the script does not run at all.")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("page")
    ap.add_argument("--site-root")
    ap.add_argument("--out")
    a = ap.parse_args()
    raw = open(a.page, encoding="utf-8", errors="replace").read()
    p = Page()
    p.feed(raw)
    F = []
    base = os.path.dirname(os.path.abspath(a.page))
    root = os.path.abspath(a.site_root) if a.site_root else base

    # structure
    if not p.doctype:
        F.append(finding("HTML-DOCTYPE", "Low", "top of file", "no <!DOCTYPE html>", "Add <!DOCTYPE html> so browsers use standards mode."))
    lang = p.html_attrs.get("lang", "")
    if not lang:
        F.append(finding("HTML-LANG", "Medium", "<html>", "no lang attribute", "Set lang (ar or en) so screen readers and fonts behave."))
    if p.text_arabic and p.html_attrs.get("dir", "").lower() != "rtl" and lang.lower().startswith("ar") is False:
        F.append(finding("HTML-DIR", "Medium", "<html>", "Arabic text present but no dir=\"rtl\"/lang=\"ar\" on <html>",
                         "For an Arabic-first page set <html lang=\"ar\" dir=\"rtl\">; for bilingual pages set dir per section."))
    if not any(m.get("charset") or "charset" in m.get("content", "").lower() for m in p.meta):
        F.append(finding("HTML-CHARSET", "Medium", "<head>", "no charset meta", "Add <meta charset=\"utf-8\"> (Arabic text can break without it)."))
    if not any(m.get("name", "").lower() == "viewport" for m in p.meta):
        F.append(finding("HTML-VIEWPORT", "High", "<head>", "no viewport meta", "Add <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\"> or the page will be tiny on phones."))
    if not p.title.strip():
        F.append(finding("HTML-TITLE", "Low", "<head>", "empty or missing <title>", "Add a clear page title."))

    # accessibility
    for line, at in p.imgs:
        if "alt" not in at:
            F.append(finding("A11Y-ALT", "Medium", f"line {line}", f"<img src=\"{at.get('src','')[:60]}\"> without alt",
                             "Add alt text (or alt=\"\" if purely decorative)."))
    for line, tag, at, wrapped in p.controls:
        cid = at.get("id")
        named = wrapped or (cid and cid in p.labels_for) or at.get("aria-label") or at.get("aria-labelledby") or at.get("title")
        if not named and (tag != "input" or at.get("type", "").lower() in LABELLED_TYPES):
            F.append(finding("A11Y-LABEL", "Medium", f"line {line}", f"<{tag} {('id=' + cid) if cid else ''} type={at.get('type','')}> has no label",
                             "Add a <label for=...> (a placeholder is not a label)."))
    for line, at, text in p.buttons:
        if not text.strip() and not at.get("aria-label") and not at.get("title"):
            F.append(finding("A11Y-BUTTON", "Medium", f"line {line}", "button without text or aria-label", "Give every button a visible or aria label."))
    for i, ls in p.ids.items():
        if len(ls) > 1:
            F.append(finding("HTML-DUP-ID", "High", f"lines {ls}", f"id=\"{i}\" used {len(ls)} times",
                             "ids must be unique; scripts using getElementById will pick the wrong element."))
    prev = 0
    for line, lvl in p.headings:
        if prev and lvl > prev + 1:
            F.append(finding("A11Y-HEADINGS", "Low", f"line {line}", f"h{prev} followed by h{lvl}", "Do not skip heading levels."))
        prev = lvl

    # links
    for line, tag, href in p.links:
        h = href.split("#")[0].split("?")[0]
        if not h or re.match(r"^[a-z][a-z0-9+.-]*:", h, re.I) or h.startswith("//") or h.startswith("data:"):
            continue
        target = os.path.join(root, h.lstrip("/")) if h.startswith("/") else os.path.join(base, h)
        if not os.path.exists(target):
            F.append(finding("LINK-BROKEN", "High", f"line {line}", f"<{tag}> → {href} (file not found)", "Fix the path or add the missing file."))

    # javascript
    node_used = shutil.which("node") is not None
    for line, code, src in p.scripts:
        if src:
            if re.match(r"^(https?:)?//", src):
                continue
            path = os.path.join(base, src)
            if os.path.exists(path):
                code = open(path, encoding="utf-8", errors="replace").read()
                label, base_line = src, 1
            else:
                continue
        else:
            label, base_line = "inline script", line
        if not code.strip():
            continue
        syn = node_syntax(code, label, base_line)
        if syn:
            F += syn
        F += js_checks(code, base_line, label)

    # maintainability
    size_kb = round(os.path.getsize(a.page) / 1024, 1)
    if size_kb > 1500:
        F.append(finding("MAINT-SIZE", "Low", "file", f"{size_kb} KB", "Large single files load slowly on phones; consider splitting assets or lazy-loading libraries."))
    plain = re.sub(r"<[^>]+>", " ", raw)
    if not re.search(r"(v|version|الإصدار|إصدار|النسخة|نسخة)\s*[:=]?\s*\d+\.\d+", plain, re.I):
        F.append(finding("MAINT-VERSION", "Medium", "page", "no visible version marker found",
                         "Show the version (for example v1.2.0) on screen and in exports so every result can be traced to a version."))

    order = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3}
    F.sort(key=lambda f: (order[f["severity"]], f["id"]))
    counts = {k: sum(1 for f in F if f["severity"] == k) for k in order}
    report = {"page": a.page, "size_kb": size_kb, "scripts": len(p.scripts), "counts": counts, "findings": F,
              "not_checked": (["JS syntax (node not installed)"] if not node_used else []) +
                             ["runtime errors, layout, contrast, focus, real mobile rendering (use browser_check.py)"],
              "note": "Static evidence only. Confirm each finding before fixing; some numbers flagged as rules may be harmless."}
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
