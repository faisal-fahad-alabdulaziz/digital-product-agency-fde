"""Shared helpers for the warehouse-ops-fde calculators.

Standard library only, except optional openpyxl for .xlsx input.
Every calculator prints a JSON summary to stdout and can write row-level
results to CSV with --out. Rows that cannot be computed are never guessed:
they are returned with status "review" and a reason.
"""
from __future__ import annotations

import csv
import json
import math
import os
import re
import sys
from datetime import datetime, time, timedelta

DT_FORMATS = (
    "%Y-%m-%d %H:%M:%S",
    "%Y-%m-%d %H:%M",
    "%Y-%m-%dT%H:%M:%S",
    "%Y-%m-%dT%H:%M",
    "%d/%m/%Y %H:%M:%S",
    "%d/%m/%Y %H:%M",
    "%m/%d/%Y %H:%M:%S",
    "%m/%d/%Y %H:%M",
    "%Y/%m/%d %H:%M:%S",
    "%Y/%m/%d %H:%M",
)
DATE_FORMATS = ("%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%Y/%m/%d")


# ---------------------------------------------------------------- input
def read_table(path: str, sheet: str | None = None) -> list[dict]:
    """Read CSV/TSV/XLSX into a list of dicts with trimmed header names."""
    ext = os.path.splitext(path)[1].lower()
    if ext in (".xlsx", ".xlsm"):
        try:
            import openpyxl  # type: ignore
        except ImportError:
            fail("openpyxl is required for .xlsx input (pip install openpyxl), or export to CSV")
        wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
        ws = wb[sheet] if sheet else wb.worksheets[0]
        rows = list(ws.iter_rows(values_only=True))
        if not rows:
            return []
        header = [str(h).strip() if h is not None else f"col_{i}" for i, h in enumerate(rows[0])]
        out = []
        for r in rows[1:]:
            if r is None or all(v is None or str(v).strip() == "" for v in r):
                continue
            out.append({header[i]: ("" if v is None else v) for i, v in enumerate(r) if i < len(header)})
        return out
    delim = "\t" if ext in (".tsv", ".tab") else ","
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f, delimiter=delim)
        out = []
        for r in reader:
            if all((v or "").strip() == "" for v in r.values() if isinstance(v, str)):
                continue
            out.append({(k or "").strip(): (v.strip() if isinstance(v, str) else v) for k, v in r.items()})
        return out


def require_columns(rows: list[dict], cols: list[str]) -> None:
    if not rows:
        fail("the file has no data rows")
    missing = [c for c in cols if c and c not in rows[0]]
    if missing:
        fail(f"missing column(s): {missing}. Available: {list(rows[0].keys())}")


# ---------------------------------------------------------------- parsing
def blank(v) -> bool:
    return v is None or (isinstance(v, str) and v.strip() == "")


def to_num(v):
    """Return float or None. Accepts '1,234.5'; rejects text."""
    if blank(v):
        return None
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return None if (isinstance(v, float) and math.isnan(v)) else float(v)
    s = str(v).strip().replace(",", "")
    try:
        return float(s)
    except ValueError:
        return None


def parse_dt(v):
    if blank(v):
        return None
    if isinstance(v, datetime):
        return v
    s = str(v).strip()
    for fmt in DT_FORMATS:
        try:
            return datetime.strptime(s, fmt)
        except ValueError:
            pass
    return None


def parse_date(v):
    if blank(v):
        return None
    if isinstance(v, datetime):
        return v.date()
    s = str(v).strip()[:10]
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            pass
    return None


def parse_clock(v):
    """'HH:MM' or 'HH:MM:SS' or datetime -> time."""
    if blank(v):
        return None
    if isinstance(v, datetime):
        return v.time()
    if isinstance(v, time):
        return v
    s = str(v).strip()
    for fmt in ("%H:%M:%S", "%H:%M"):
        try:
            return datetime.strptime(s, fmt).time()
        except ValueError:
            pass
    dt = parse_dt(s)
    return dt.time() if dt else None


def in_window(t: time, start: time, end: time) -> bool:
    """True if t is inside [start, end). Handles overnight windows (22:00-08:00)."""
    if start <= end:
        return start <= t < end
    return t >= start or t < end


# ---------------------------------------------------------------- statistics
PERCENTILE_METHODS = ("linear", "exclusive", "nearest_rank", "lower", "higher")


def percentile(values, p: float, method: str = "linear"):
    """p in 0..100.
    linear       = Excel PERCENTILE.INC / numpy default
    exclusive    = Excel PERCENTILE.EXC (None if p outside its valid range)
    nearest_rank = smallest value with at least p% of data at or below it
    lower/higher = numpy 'lower'/'higher'
    """
    xs = sorted(float(x) for x in values)
    n = len(xs)
    if n == 0:
        return None
    if method not in PERCENTILE_METHODS:
        fail(f"unknown percentile method {method!r}; use one of {PERCENTILE_METHODS}")
    q = p / 100.0
    if method == "nearest_rank":
        k = max(1, math.ceil(q * n))
        return xs[k - 1]
    if method == "exclusive":
        pos = q * (n + 1)
        if pos < 1 or pos > n:
            return None
        lo = math.floor(pos)
        frac = pos - lo
        if lo >= n:
            return xs[-1]
        return xs[lo - 1] + frac * (xs[lo] - xs[lo - 1])
    pos = q * (n - 1)
    lo, hi = math.floor(pos), math.ceil(pos)
    if method == "lower":
        return xs[lo]
    if method == "higher":
        return xs[hi]
    return xs[lo] + (pos - lo) * (xs[hi] - xs[lo])


def pct(part, whole, nd=1):
    return None if not whole else round(100.0 * part / whole, nd)


# ---------------------------------------------------------------- output
def emit(summary: dict, rows_out: list[dict] | None = None, out_path: str | None = None) -> None:
    if out_path and rows_out is not None:
        cols = []
        for r in rows_out:
            for k in r:
                if k not in cols:
                    cols.append(k)
        with open(out_path, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            w.writerows(rows_out)
        summary["row_level_output"] = out_path
    print(json.dumps(summary, ensure_ascii=False, indent=2, default=str))


def fail(msg: str) -> None:
    print(json.dumps({"error": msg}, ensure_ascii=False), file=sys.stderr)
    sys.exit(2)


def load_config(path: str | None, default: dict | None = None) -> dict:
    if not path:
        return dict(default or {})
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def regex_group(pattern: str, value) -> str | None:
    if blank(value):
        return None
    m = re.search(pattern, str(value))
    if not m:
        return None
    return m.group(1) if m.groups() else m.group(0)
