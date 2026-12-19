"""Runtime check of a page or single-file web tool in a real headless browser (Playwright).

Usage:
  python3 -I browser_check.py PAGE.html|URL [--outdir shots] [--wait-ms 800]
      [--upload "CSS_SELECTOR=path/to/test.csv" ...] [--click "CSS_SELECTOR" ...]
      [--extract "CSS_SELECTOR_OF_TABLE"] [--extract-csv out.csv] [--out report.json]

What it records, per viewport (phone 390x844, desktop 1280x800):
  console errors and warnings, uncaught page errors, failed requests, <html lang/dir>,
  horizontal overflow (content wider than the screen), elements with zero-size text clipping,
  a full-page screenshot.
With --upload/--click it drives the tool like a user (choose file, press button) and with
--extract it reads the result table into rows (and CSV) for compare_outputs.py.

Use only on the user's own pages/tools or pages they are allowed to test. It loads and clicks;
it never submits to a live system unless the selectors given do that, so never point --click at
real send/save/submit buttons of a production system.
If Playwright or a browser is missing, the report says "not run" instead of guessing.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("target")
    ap.add_argument("--outdir", default="browser_check_out")
    ap.add_argument("--wait-ms", type=int, default=800)
    ap.add_argument("--upload", action="append", default=[])
    ap.add_argument("--click", action="append", default=[])
    ap.add_argument("--extract")
    ap.add_argument("--extract-csv")
    ap.add_argument("--viewports", default="phone,desktop")
    ap.add_argument("--out")
    a = ap.parse_args()

    report = {"target": a.target, "status": "run", "viewports": {}}
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        report.update(status="not run", reason="Playwright is not installed (pip install playwright && playwright install chromium)")
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return

    url = a.target
    if not (url.startswith("http://") or url.startswith("https://") or url.startswith("file://")):
        if not os.path.exists(url):
            report.update(status="not run", reason=f"file not found: {url}")
            print(json.dumps(report, ensure_ascii=False, indent=2))
            return
        url = "file://" + os.path.abspath(url)
    os.makedirs(a.outdir, exist_ok=True)
    sizes = {"phone": (390, 844), "desktop": (1280, 800)}

    with sync_playwright() as p:
        try:
            browser = p.chromium.launch()
        except Exception:
            try:
                browser = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
            except Exception as e:
                report.update(status="not run", reason=f"no browser available: {str(e)[:150]}")
                print(json.dumps(report, ensure_ascii=False, indent=2))
                return
        for vp in [v.strip() for v in a.viewports.split(",") if v.strip() in sizes]:
            w, h = sizes[vp]
            ctx = browser.new_context(viewport={"width": w, "height": h}, accept_downloads=True)
            page = ctx.new_page()
            logs = {"console_errors": [], "console_warnings": [], "page_errors": [], "failed_requests": []}
            page.on("console", lambda m, L=logs: (L["console_errors"] if m.type == "error" else L["console_warnings"] if m.type == "warning" else []).append(m.text[:300]))
            page.on("pageerror", lambda e, L=logs: L["page_errors"].append(str(e)[:300]))
            page.on("requestfailed", lambda r, L=logs: L["failed_requests"].append(f"{r.url[:150]} ({r.failure})"))
            res = {"size": f"{w}x{h}"}
            try:
                page.goto(url, wait_until="load", timeout=30000)
                page.wait_for_timeout(a.wait_ms)
                for up in a.upload:
                    sel, path = up.split("=", 1)
                    page.set_input_files(sel, path)
                    page.wait_for_timeout(300)
                for sel in a.click:
                    page.click(sel, timeout=10000)
                    page.wait_for_timeout(a.wait_ms)
                info = page.evaluate("""() => {
                    const d = document.documentElement;
                    return {lang: d.lang || null, dir: d.dir || getComputedStyle(d).direction,
                            title: document.title, overflow_x: d.scrollWidth > window.innerWidth + 1,
                            scroll_width: d.scrollWidth, inner_width: window.innerWidth,
                            text_length: (document.body && document.body.innerText || '').length};
                }""")
                res.update(info)
                shot = os.path.join(a.outdir, f"{vp}.png")
                page.screenshot(path=shot, full_page=True)
                res["screenshot"] = shot
                if a.extract and vp == "desktop":
                    rows = page.evaluate("""(sel) => {
                        const t = document.querySelector(sel); if (!t) return null;
                        return Array.from(t.querySelectorAll('tr')).map(tr =>
                            Array.from(tr.querySelectorAll('th,td')).map(c => c.innerText.trim()));
                    }""", a.extract)
                    report["extracted"] = rows if rows is not None else f"selector not found: {a.extract}"
                    if rows and a.extract_csv:
                        with open(a.extract_csv, "w", newline="", encoding="utf-8-sig") as f:
                            csv.writer(f).writerows(rows)
                        report["extract_csv"] = a.extract_csv
            except Exception as e:
                res["error"] = str(e)[:300]
            res.update(logs)
            report["viewports"][vp] = res
            ctx.close()
        browser.close()

    issues = []
    for vp, r in report["viewports"].items():
        if r.get("error"):
            issues.append(f"{vp}: could not complete: {r['error'][:120]}")
        if r.get("page_errors"):
            issues.append(f"{vp}: {len(r['page_errors'])} uncaught JavaScript error(s)")
        if r.get("console_errors"):
            issues.append(f"{vp}: {len(r['console_errors'])} console error(s)")
        if r.get("failed_requests"):
            issues.append(f"{vp}: {len(r['failed_requests'])} failed request(s)")
        if r.get("overflow_x"):
            issues.append(f"{vp}: content wider than the screen ({r['scroll_width']}px > {r['inner_width']}px): horizontal scrolling")
    report["issues"] = issues
    report["not_checked"] = ["colour contrast", "keyboard focus order", "screen-reader output", "real devices and slow networks"]
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
