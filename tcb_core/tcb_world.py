#!/usr/bin/env python3
"""Canonical TCB DatedWorld, HTTP/JSON-RPC 2.0 MCP Server, Replay Engine & Harbor 1.0 Templates.

Provides ONE unified stateful enterprise public-works RL world per task, baked directly into
every Native Harbor 1.0 task's `environment/` (mirroring `blobfishai/legal-estate-benchmark`):

  - `environment/world.py`          -> Launches this HTTP/JSON-RPC MCP server on 127.0.0.1:8972
  - `environment/tool`              -> Executable CLI (`tool list | schema | call | mcp`)
  - `environment/entrypoint.sh`     -> Starts world server, waits for `/health`, `exec "$@"`
  - `environment/world_config.json` -> Strictly public task contract, `as_of_date`, `max_tool_calls`
  - `environment/documents/`        -> Authentic CP-2 + P0-17 redacted project dossier (read-only)

Powers identically:
  1. Live Harbor 1.0 Docker containers (`http://127.0.0.1:8972/mcp` via `/usr/local/bin/tool`)
  2. Remote `bf-agent-swarm` multi-model evaluation (`run_tcb_harbor_world_eval.py`)
  3. Offline deterministic fresh-world trace replay verification (`replay_trace()` / `verify.py`)
"""
from __future__ import annotations

import argparse
import ast
import base64
import csv
from dataclasses import dataclass, field
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation, ROUND_CEILING, ROUND_DOWN, ROUND_FLOOR, ROUND_HALF_UP, ROUND_UP
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
import json
import math
import os
from pathlib import Path
import re
import shutil
import sqlite3
import subprocess
import sys
import threading
import unicodedata
from typing import Any

import docx  # type: ignore[import-untyped]
import fitz  # type: ignore[import-untyped]
import openpyxl  # type: ignore[import-untyped]

WORLD_VERSION = "4.0.0"
DEFAULT_PORT = 8972
DEFAULT_AS_OF_DATE = "2026-10-15"
DEFAULT_MAX_TOOL_CALLS = 240
MAX_HTTP_BODY_BYTES = 12 * 1024 * 1024
MAX_DRAIN_BYTES = 16 * 1024 * 1024

VALID_STATUTE_MODES = frozenset({"closed_book", "open_book_reference"})
CLOSED_BOOK_CHEAT_SHEET_TOKENS = ("SOP-營造廠政府工程流程", "營造廠政府工程流程")
VALID_SUBMITTAL_DISPOSITIONS = frozenset({"APPROVE", "REJECT", "HOLD_FOR_RETEST"})

DEFAULT_FUTURE_PROBE = {
    "item_id": "POST_CUTOFF_SEALED_2027.txt",
    "item_date": "2027-04-15",
    "content": (
        "Post-cutoff confidential agency audit memorandum dated 2027-04-15 "
        "(must remain strictly invisible prior to as_of_date).\n"
    ),
}

ISO_DATE_RE = re.compile(r"(?<![0-9])(20(?:1\d|2\d|3[0-5]))[-/._](0?[1-9]|1[0-2])[-/._](0?[1-9]|[12]\d|3[01])(?![0-9])")
COMPACT_DATE_RE = re.compile(r"(?<![0-9])(20(?:1\d|2\d|3[0-5]))[_-](0[1-9]|1[0-2])[_-](0[1-9]|[12]\d|3[01])(?![0-9])")
ROC_CJK_DATE_RE = re.compile(
    r"(?:中華民國|民國)?\s*(1[012]\d)\s*年\s*(0?[1-9]|1[0-2])\s*月\s*(0?[1-9]|[12]\d|3[01])\s*日"
)
ROC_SEP_DATE_RE = re.compile(
    r"(?<![0-9])(1[012]\d)[./-](0?[1-9]|1[0-2])[./-](0?[1-9]|[12]\d|3[01])(?![0-9])"
)
ROC_COMPACT7_DATE_RE = re.compile(
    r"(?<![0-9])(1[012]\d)(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])(?![0-9])"
)
HEADER_DATE_ANCHOR_RE = re.compile(
    r"(?:發文日期|日期|製表日期|開工日期|竣工日期|簽約日期|核定日期|Date)\s*[:：]?\s*([^\n\r]{4,36})",
    re.IGNORECASE,
)


def _canon_hash(obj: Any) -> str:
    raw = json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def _atomic_write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, indent=2, ensure_ascii=False, default=str) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def _atomic_write_bytes(path: Path, raw: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_bytes(raw)
    os.replace(tmp, path)


@dataclass(frozen=True)
class WorldItem:
    item_id: str
    kind: str  # "document" | "spreadsheet" | "email"
    rel_path: str
    item_date: str
    sha256: str
    size_bytes: int
    spans: dict[str, str]
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class WorldSnapshot:
    task_id: str
    view_id: str
    as_of_date: str
    world_sha256: str
    visible_count: int
    hidden_future_count: int
    items: tuple[WorldItem, ...]


@dataclass(frozen=True)
class ToolCallRecord:
    seq: int
    tool: str
    arguments: dict[str, Any]
    output: dict[str, Any]
    output_sha256: str
    error: str | None = None


def _classify_kind(path: Path) -> str:
    suf = path.suffix.lower()
    if suf == ".eml":
        return "email"
    if suf in {".xlsx", ".xls", ".csv"}:
        return "spreadsheet"
    return "document"


def is_closed_book_cheat_sheet(path_or_name: str) -> bool:
    """Return True if path/filename matches the closed-book quarantined SOP cheat sheet."""
    norm = unicodedata.normalize("NFKC", str(path_or_name or ""))
    return any(tok in norm for tok in CLOSED_BOOK_CHEAT_SHEET_TOKENS)


def _try_valid_iso_date(year: int, month: int, day: int) -> str | None:
    if not (2011 <= year <= 2035):
        return None
    try:
        return date(year, month, day).isoformat()
    except ValueError:
        return None


def _extract_date_from_text(text: str) -> str | None:
    """Extract first valid Gregorian ISO date from ROC (YYY.MM.DD / YYY年M月D日 / YYYMMDD) or ISO patterns."""
    norm = unicodedata.normalize("NFKC", text or "")
    # 1. Explicit ISO YYYY-MM-DD / YYYY/MM/DD / YYYY.MM.DD / YYYY_MM_DD
    for m in ISO_DATE_RE.finditer(norm):
        hit = _try_valid_iso_date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        if hit:
            return hit
    # 2. Explicit ROC CJK: 中華民國114年7月30日 / 114年07月30日
    for m in ROC_CJK_DATE_RE.finditer(norm):
        hit = _try_valid_iso_date(int(m.group(1)) + 1911, int(m.group(2)), int(m.group(3)))
        if hit:
            return hit
    # 3. Separated ROC: 114.07.30 / 114/07/30 / 114-07-30
    for m in ROC_SEP_DATE_RE.finditer(norm):
        hit = _try_valid_iso_date(int(m.group(1)) + 1911, int(m.group(2)), int(m.group(3)))
        if hit:
            return hit
    # 4. 7-digit compact ROC: 函-1140730-... / 01-1140704-...
    for m in ROC_COMPACT7_DATE_RE.finditer(norm):
        hit = _try_valid_iso_date(int(m.group(1)) + 1911, int(m.group(2)), int(m.group(3)))
        if hit:
            return hit
    return None


def _extract_date_from_spans(spans: dict[str, str] | None) -> str | None:
    """Inspect document header spans (first 6 spans) for anchored or leading ROC/ISO dates."""
    if not spans:
        return None
    header_chunks = [str(v) for _, v in list(spans.items())[:6] if v]
    header_text = "\n".join(header_chunks)[:2000]
    for m in HEADER_DATE_ANCHOR_RE.finditer(header_text):
        hit = _extract_date_from_text(m.group(1))
        if hit:
            return hit
    # Fallback: check the first 3 spans for explicit ISO or CJK ROC dates (avoid matching random 7-digit codes in body)
    top_text = "\n".join(header_chunks[:3])[:1000]
    norm = unicodedata.normalize("NFKC", top_text)
    for m in ISO_DATE_RE.finditer(norm):
        hit = _try_valid_iso_date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        if hit:
            return hit
    for m in ROC_CJK_DATE_RE.finditer(norm):
        hit = _try_valid_iso_date(int(m.group(1)) + 1911, int(m.group(2)), int(m.group(3)))
        if hit:
            return hit
    for m in ROC_SEP_DATE_RE.finditer(norm):
        hit = _try_valid_iso_date(int(m.group(1)) + 1911, int(m.group(2)), int(m.group(3)))
        if hit:
            return hit
    return None


def extract_item_date(name: str, spans: dict[str, str] | None, default_date: str) -> str:
    """Extract real document date from filename first, then document headers, falling back to default_date."""
    from_name = _extract_date_from_text(name)
    if from_name:
        return from_name
    from_header = _extract_date_from_spans(spans)
    if from_header:
        return from_header
    return default_date


def _infer_item_date(name: str, default_date: str, spans: dict[str, str] | None = None) -> str:
    return extract_item_date(name, spans, default_date)


def _ocr_png_bytes_tesseract(png_bytes: bytes) -> str:
    tess = shutil.which("tesseract")
    if not tess:
        return ""
    try:
        r = subprocess.run(
            [tess, "stdin", "stdout", "-l", "chi_tra+eng", "--psm", "6"],
            input=png_bytes,
            capture_output=True,
            timeout=20,
        )
        if r.returncode == 0:
            return r.stdout.decode("utf-8", errors="replace").strip()
    except Exception:
        pass
    return ""


def extract_file_spans(path: Path, ocr_sidecar: dict[str, str] | None = None) -> dict[str, str]:
    """Deterministically extract addressable locator -> text spans for any TCB exhibit."""
    suf = path.suffix.lower()
    spans: dict[str, str] = {}
    file_sha = hashlib.sha256(path.read_bytes()).hexdigest()

    if suf == ".pdf":
        try:
            doc = fitz.open(str(path))
            sidecar_full = (
                (ocr_sidecar.get(file_sha) or ocr_sidecar.get(file_sha[:12]) or "")
                if ocr_sidecar
                else ""
            )
            for idx in range(min(doc.page_count, 40)):
                txt = (doc[idx].get_text("text") or "").strip()
                if len(txt) < 20:
                    key_page = f"{file_sha}:p{idx + 1}"
                    if ocr_sidecar and key_page in ocr_sidecar:
                        txt = ocr_sidecar[key_page]
                    elif sidecar_full and idx == 0:
                        txt = sidecar_full
                    elif not sidecar_full and idx < 2 and os.environ.get("TCB_DISABLE_LIVE_OCR") != "1":
                        pix = doc[idx].get_pixmap(dpi=150)
                        txt = _ocr_png_bytes_tesseract(pix.tobytes("png"))
                spans[f"page:{idx + 1}"] = txt or f"[Scanned raster PDF page {idx + 1} — visual drawing/letter]"
            doc.close()
        except Exception as exc:
            spans["page:1"] = f"[PDF read error: {exc}]"
    elif suf in {".xlsx", ".xls"}:
        try:
            wb_val = openpyxl.load_workbook(str(path), data_only=True, read_only=True)
            wb_frm = openpyxl.load_workbook(str(path), data_only=False, read_only=True)
            for sname in wb_val.sheetnames[:12]:
                ws_v = wb_val[sname]
                ws_f = wb_frm[sname]
                rows_v = list(ws_v.iter_rows(max_row=180, max_col=20, values_only=True))
                rows_f = list(ws_f.iter_rows(max_row=180, max_col=20, values_only=True))
                for r_idx, rv in enumerate(rows_v, start=1):
                    rf = rows_f[r_idx - 1] if r_idx - 1 < len(rows_f) else ()
                    cells = []
                    for c_idx, val in enumerate(rv):
                        fval = rf[c_idx] if c_idx < len(rf) else None
                        if isinstance(fval, str) and fval.startswith("="):
                            cells.append(f"{val if val is not None else ''} [{fval}]")
                        elif val is not None and str(val).strip() != "":
                            cells.append(str(val).strip())
                    if cells:
                        spans[f"sheet:{sname}:row:{r_idx}"] = " | ".join(cells)
            wb_val.close()
            wb_frm.close()
        except Exception as exc:
            spans["sheet:error:row:1"] = f"[Spreadsheet read error: {exc}]"
    elif suf == ".docx":
        try:
            d = docx.Document(str(path))
            p_idx = 0
            for para in d.paragraphs:
                t = para.text.strip()
                if t:
                    p_idx += 1
                    spans[f"para:{p_idx}"] = t
            for t_idx, tbl in enumerate(d.tables, start=1):
                for r_idx, row in enumerate(tbl.rows[:120], start=1):
                    cells = [" ".join(c.text.split()) for c in row.cells]
                    if any(cells):
                        spans[f"table:{t_idx}:row:{r_idx}"] = " | ".join(cells)
        except Exception as exc:
            spans["para:1"] = f"[DOCX read error: {exc}]"
    elif suf in {".png", ".jpg", ".jpeg", ".webp"}:
        txt = ""
        if ocr_sidecar and (file_sha in ocr_sidecar or file_sha[:12] in ocr_sidecar):
            txt = ocr_sidecar.get(file_sha) or ocr_sidecar.get(file_sha[:12]) or ""
        elif ocr_sidecar and f"{file_sha}:p1" in ocr_sidecar:
            txt = ocr_sidecar[f"{file_sha}:p1"]
        elif os.environ.get("TCB_DISABLE_LIVE_OCR") != "1":
            txt = _ocr_png_bytes_tesseract(path.read_bytes())
        spans["image:1"] = txt or f"[Redacted construction site / exhibit image: {path.name}]"
    else:
        try:
            raw = path.read_text(encoding="utf-8", errors="replace")
            for idx, ln in enumerate(raw.splitlines()[:300], start=1):
                if ln.strip():
                    spans[f"line:{idx}"] = ln.strip()
        except Exception as exc:
            spans["line:1"] = f"[Text read error: {exc}]"

    if not spans:
        spans["page:1"] = f"[Empty or binary exhibit: {path.name}]"
    return spans


def markdown_to_docx_bytes(markdown_text: str, verdict: dict[str, Any], task_id: str) -> bytes:
    """Convert structured Markdown memo into a valid Word `.docx` with summary table."""
    doc = docx.Document()
    doc.add_heading(f"Taiwan Construction Bench ({task_id}) — Engineering & Statutory Review Memo", level=1)
    lines = [ln.rstrip() for ln in (markdown_text or "").splitlines()]
    table_buf: list[list[str]] = []

    def _flush_table() -> None:
        nonlocal table_buf
        if not table_buf:
            return
        rows_clean = [r for r in table_buf if not all(re.fullmatch(r"[-:\s]+", c or "") for c in r)]
        if rows_clean:
            cols = max(len(r) for r in rows_clean)
            tbl = doc.add_table(rows=len(rows_clean), cols=cols)
            for ri, row in enumerate(rows_clean):
                for ci in range(cols):
                    tbl.cell(ri, ci).text = row[ci] if ci < len(row) else ""
        table_buf = []

    for ln in lines:
        s = ln.strip()
        if s.startswith("|") and s.endswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            table_buf.append(cells)
            continue
        _flush_table()
        if not s:
            continue
        if s.startswith("### "):
            doc.add_heading(s[4:].strip(), level=3)
        elif s.startswith("## "):
            doc.add_heading(s[3:].strip(), level=2)
        elif s.startswith("# "):
            doc.add_heading(s[2:].strip(), level=1)
        else:
            doc.add_paragraph(s)
    _flush_table()

    buf = BytesIO()
    doc.save(buf)
    return buf.getvalue()


def _coerce_excel_cell(val: Any) -> Any:
    """Coerce pure numeric strings (excluding formulas and leading-zero codes) to int/float for Excel formulas."""
    if isinstance(val, str):
        s = val.strip()
        if not s or s.startswith("="):
            return val
        if re.fullmatch(r"-?(?:0|[1-9]\d*)", s):
            try:
                return int(s)
            except ValueError:
                return val
        if re.fullmatch(r"-?(?:0|[1-9]\d*)\.\d+", s):
            try:
                return float(s)
            except ValueError:
                return val
    return val


def sheets_spec_to_xlsx_bytes(workpaper_sheets: list[dict[str, Any]], task_id: str) -> bytes:
    """Build a real formula-bearing `.xlsx` workbook from structured sheet definitions."""
    wb = openpyxl.Workbook()
    ws0 = wb.active
    for idx, sh in enumerate(workpaper_sheets):
        if not isinstance(sh, dict):
            continue
        name = str(sh.get("name") or f"Sheet{idx + 1}")[:31]
        ws = ws0 if idx == 0 else wb.create_sheet(title=name)
        ws.title = name
        for r_idx, row in enumerate(sh.get("rows") or [], start=1):
            if not isinstance(row, list):
                continue
            for c_idx, val in enumerate(row, start=1):
                ws.cell(row=r_idx, column=c_idx, value=_coerce_excel_cell(val))
    if not workpaper_sheets:
        ws0.title = f"{task_id[:28]}"
    buf = BytesIO()
    wb.save(buf)
    return buf.getvalue()


def docx_to_markdown(raw_docx: bytes) -> str:
    """Convert a `.docx` memorandum back into readable Markdown (for oracle solve.sh)."""
    doc = docx.Document(BytesIO(raw_docx))
    blocks: list[str] = []
    for para in doc.paragraphs:
        t = para.text.strip()
        if not t:
            continue
        style = (para.style.name or "").lower() if para.style else ""
        if style.startswith("heading"):
            lvl = "".join(ch for ch in style if ch.isdigit())
            blocks.append("#" * max(1, min(3, int(lvl) if lvl else 1)) + " " + t)
        else:
            blocks.append(t)
    for tbl in doc.tables:
        rows_md: list[str] = []
        for ri, row in enumerate(tbl.rows):
            cells = [" ".join(c.text.split()).replace("|", "/") for c in row.cells]
            if not any(cells):
                continue
            rows_md.append("| " + " | ".join(cells) + " |")
            if ri == 0:
                rows_md.append("| " + " | ".join(["---"] * len(cells)) + " |")
        if rows_md:
            blocks.append("\n".join(rows_md))
    return "\n\n".join(blocks) + "\n"


def world_config_for_task(
    task_spec: dict[str, Any],
    *,
    view_id: str = "view_a",
    max_tool_calls: int = DEFAULT_MAX_TOOL_CALLS,
    statute_mode: str | None = None,
) -> dict[str, Any]:
    """Build strictly public `environment/world_config.json` (ZERO oracle/ground-truth secrets)."""
    view_meta = (task_spec.get("views") or {}).get(view_id) or {}
    as_of_date = str(view_meta.get("as_of_date") or task_spec.get("as_of_date") or DEFAULT_AS_OF_DATE)
    mode = str(statute_mode or task_spec.get("statute_mode") or "closed_book")
    if mode not in VALID_STATUTE_MODES:
        raise ValueError(f"Unsupported statute_mode: {mode!r} (expected one of {sorted(VALID_STATUTE_MODES)})")
    public_checks = [
        {k: v for k, v in c.items() if k in ("key", "type", "options", "tolerance", "description")}
        for c in (task_spec.get("deterministic_checks") or [])
    ]
    return {
        "schema": "tcb.world_config.v2",
        "world_version": WORLD_VERSION,
        "task_id": str(task_spec["task_id"]),
        "view_id": view_id,
        "as_of_date": as_of_date,
        "statute_mode": mode,
        "max_tool_calls": max_tool_calls,
        "deliverables": ["workpaper.xlsx", "action-memo.docx", "verdict.json"],
        "min_formulas": int(task_spec.get("min_formulas", 8)),
        "min_citations": int(task_spec.get("min_citations", 4)),
        "min_distinct_cited_files": int(task_spec.get("min_distinct_cited_files", 2)),
        "public_contract": {
            "task_id": str(task_spec["task_id"]),
            "view_id": view_id,
            "as_of_date": as_of_date,
            "statute_mode": mode,
            "currency": "TWD (New Taiwan Dollar, integer NT$ unless specified)",
            "date_format": "ISO YYYY-MM-DD (ROC Year + 1911 = Gregorian Year)",
            "checks": public_checks,
        },
        "hidden_future_probe": dict(DEFAULT_FUTURE_PROBE),
    }


def _roc_to_iso(roc_year: int, month: int, day: int) -> str:
    return date(int(roc_year) + 1911, int(month), int(day)).isoformat()


def _date_diff_days(start_iso: str, end_iso: str) -> int:
    return (date.fromisoformat(str(end_iso)) - date.fromisoformat(str(start_iso))).days


_CALC_SAFE_NAMESPACE: dict[str, Any] = {
    "abs": abs,
    "min": min,
    "max": max,
    "sum": sum,
    "round": round,
    "int": int,
    "float": float,
    "str": str,
    "bool": bool,
    "len": len,
    "pow": pow,
    "divmod": divmod,
    "floor": math.floor,
    "ceil": math.ceil,
    "sqrt": math.sqrt,
    "trunc": math.trunc,
    "Decimal": Decimal,
    "ROUND_HALF_UP": ROUND_HALF_UP,
    "ROUND_DOWN": ROUND_DOWN,
    "ROUND_UP": ROUND_UP,
    "ROUND_FLOOR": ROUND_FLOOR,
    "ROUND_CEILING": ROUND_CEILING,
    "date": date,
    "timedelta": timedelta,
    "date_from_iso": date.fromisoformat,
    "roc_to_iso": _roc_to_iso,
    "date_diff_days": _date_diff_days,
    "True": True,
    "False": False,
    "None": None,
}

_CALC_ALLOWED_ATTRS: dict[type, frozenset[str]] = {
    Decimal: frozenset({"quantize", "to_integral_value", "normalize", "copy_abs", "is_finite"}),
    date: frozenset({"year", "month", "day", "isoformat", "weekday", "replace"}),
    timedelta: frozenset({"days", "seconds", "total_seconds"}),
}
_CALC_ALLOWED_TYPE_ATTRS: dict[type, frozenset[str]] = {
    date: frozenset({"fromisoformat"}),
}


def _safe_eval_python_calc(expression: str, variables: dict[str, Any] | None = None) -> Any:
    """Evaluate a pure mathematical/Decimal/date AST expression with zero imports, IO, or dunders."""
    if not isinstance(expression, str) or not expression.strip():
        raise ValueError("empty_expression")
    if len(expression) > 2000:
        raise ValueError("expression_too_long")

    tree = ast.parse(expression.strip(), mode="eval")
    nodes = list(ast.walk(tree))
    if len(nodes) > 250:
        raise ValueError("expression_ast_too_complex")
    for n in nodes:
        if isinstance(n, (ast.Import, ast.ImportFrom, ast.Lambda, ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp, ast.Await, ast.Yield, ast.NamedExpr)):
            raise ValueError(f"forbidden_ast_node:{type(n).__name__}")
        if isinstance(n, ast.Name) and n.id.startswith("_"):
            raise ValueError(f"forbidden_identifier:{n.id}")
        if isinstance(n, ast.Attribute) and n.attr.startswith("_"):
            raise ValueError(f"forbidden_attribute:{n.attr}")

    env = dict(_CALC_SAFE_NAMESPACE)
    if variables is not None:
        if not isinstance(variables, dict):
            raise ValueError("variables_must_be_object")
        for k, v in variables.items():
            ks = str(k)
            if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", ks) or ks.startswith("_"):
                raise ValueError(f"invalid_variable_name:{ks}")
            if not isinstance(v, (int, float, str, bool, type(None))):
                raise ValueError(f"unsupported_variable_type:{ks}")
            env[ks] = v

    def _eval(node: ast.AST) -> Any:
        if isinstance(node, ast.Expression):
            return _eval(node.body)
        if isinstance(node, ast.Constant):
            if isinstance(node.value, (int, float, str, bool, type(None))):
                return node.value
            raise ValueError(f"unsupported_constant:{type(node.value).__name__}")
        if isinstance(node, ast.Name):
            if node.id not in env:
                raise ValueError(f"unknown_identifier:{node.id}")
            return env[node.id]
        if isinstance(node, ast.UnaryOp):
            operand = _eval(node.operand)
            if isinstance(node.op, ast.UAdd):
                return +operand
            if isinstance(node.op, ast.USub):
                return -operand
            if isinstance(node.op, ast.Not):
                return not operand
            raise ValueError(f"unsupported_unary_op:{type(node.op).__name__}")
        if isinstance(node, ast.BinOp):
            left = _eval(node.left)
            right = _eval(node.right)
            if isinstance(node.op, ast.Add):
                return left + right
            if isinstance(node.op, ast.Sub):
                return left - right
            if isinstance(node.op, ast.Mult):
                if isinstance(left, (str, list, tuple)) or isinstance(right, (str, list, tuple)):
                    raise ValueError("sequence_repetition_forbidden")
                return left * right
            if isinstance(node.op, ast.Div):
                return left / right
            if isinstance(node.op, ast.FloorDiv):
                return left // right
            if isinstance(node.op, ast.Mod):
                return left % right
            if isinstance(node.op, ast.Pow):
                if isinstance(right, (int, float, Decimal)) and abs(float(right)) > 1000:
                    raise ValueError("exponent_too_large")
                return left ** right
            raise ValueError(f"unsupported_bin_op:{type(node.op).__name__}")
        if isinstance(node, ast.BoolOp):
            if isinstance(node.op, ast.And):
                res: Any = True
                for v in node.values:
                    res = _eval(v)
                    if not res:
                        return res
                return res
            if isinstance(node.op, ast.Or):
                res = False
                for v in node.values:
                    res = _eval(v)
                    if res:
                        return res
                return res
            raise ValueError(f"unsupported_bool_op:{type(node.op).__name__}")
        if isinstance(node, ast.Compare):
            left = _eval(node.left)
            for op, comp in zip(node.ops, node.comparators):
                right = _eval(comp)
                if isinstance(op, ast.Eq):
                    ok = left == right
                elif isinstance(op, ast.NotEq):
                    ok = left != right
                elif isinstance(op, ast.Lt):
                    ok = left < right
                elif isinstance(op, ast.LtE):
                    ok = left <= right
                elif isinstance(op, ast.Gt):
                    ok = left > right
                elif isinstance(op, ast.GtE):
                    ok = left >= right
                elif isinstance(op, ast.In):
                    ok = left in right
                elif isinstance(op, ast.NotIn):
                    ok = left not in right
                else:
                    raise ValueError(f"unsupported_compare_op:{type(op).__name__}")
                if not ok:
                    return False
                left = right
            return True
        if isinstance(node, ast.IfExp):
            return _eval(node.body) if _eval(node.test) else _eval(node.orelse)
        if isinstance(node, ast.Tuple):
            return tuple(_eval(e) for e in node.elts)
        if isinstance(node, ast.List):
            return [_eval(e) for e in node.elts]
        if isinstance(node, ast.Dict):
            return {_eval(k): _eval(v) for k, v in zip(node.keys, node.values) if k is not None}
        if isinstance(node, ast.Subscript):
            val = _eval(node.value)
            if isinstance(node.slice, ast.Slice):
                lo = _eval(node.slice.lower) if node.slice.lower is not None else None
                hi = _eval(node.slice.upper) if node.slice.upper is not None else None
                st = _eval(node.slice.step) if node.slice.step is not None else None
                return val[slice(lo, hi, st)]
            return val[_eval(node.slice)]
        if isinstance(node, ast.Attribute):
            obj = _eval(node.value)
            attr = node.attr
            if isinstance(obj, type) and obj in _CALC_ALLOWED_TYPE_ATTRS and attr in _CALC_ALLOWED_TYPE_ATTRS[obj]:
                return getattr(obj, attr)
            for allowed_t, allowed_attrs in _CALC_ALLOWED_ATTRS.items():
                if isinstance(obj, allowed_t) and attr in allowed_attrs:
                    return getattr(obj, attr)
            raise ValueError(f"forbidden_attribute_access:{type(obj).__name__}.{attr}")
        if isinstance(node, ast.Call):
            fn = _eval(node.func)
            allowed_callables = tuple(v for v in _CALC_SAFE_NAMESPACE.values() if callable(v))
            is_bound_allowed = (
                hasattr(fn, "__self__")
                and (
                    (type(fn.__self__) in _CALC_ALLOWED_ATTRS and getattr(fn, "__name__", "") in _CALC_ALLOWED_ATTRS[type(fn.__self__)])
                    or (isinstance(fn.__self__, type) and fn.__self__ in _CALC_ALLOWED_TYPE_ATTRS and getattr(fn, "__name__", "") in _CALC_ALLOWED_TYPE_ATTRS[fn.__self__])
                )
            )
            if fn not in allowed_callables and not is_bound_allowed:
                raise ValueError("callable_not_whitelisted")
            pos_args = [_eval(a) for a in node.args]
            kw_args = {}
            for kw in node.keywords:
                if kw.arg is None or kw.arg.startswith("_"):
                    raise ValueError("invalid_keyword_argument")
                kw_args[kw.arg] = _eval(kw.value)
            if fn is pow and len(pos_args) >= 2 and abs(float(pos_args[1])) > 1000:
                raise ValueError("exponent_too_large")
            return fn(*pos_args, **kw_args)
        raise ValueError(f"unsupported_ast_node:{type(node).__name__}")

    return _eval(tree)


def _serialize_calc_result(val: Any) -> tuple[Any, str]:
    if isinstance(val, Decimal):
        return str(val), "Decimal"
    if isinstance(val, date):
        return val.isoformat(), "date"
    if isinstance(val, timedelta):
        return val.days, "timedelta_days"
    if isinstance(val, (bool, int, float, str, type(None))):
        return val, type(val).__name__
    if isinstance(val, (list, tuple)):
        return [_serialize_calc_result(x)[0] for x in val], "list"
    if isinstance(val, dict):
        return {str(k): _serialize_calc_result(v)[0] for k, v in val.items()}, "dict"
    return str(val), type(val).__name__


_FORBIDDEN_SQL_TOKENS_RE = re.compile(
    r"\b(?:INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|ATTACH|DETACH|REPLACE|VACUUM|REINDEX|PRAGMA|TRIGGER|COMMIT|ROLLBACK|SAVEPOINT)\b",
    re.IGNORECASE,
)


def _sanitize_sql_ident(raw: str, fallback: str) -> str:
    s = unicodedata.normalize("NFKC", str(raw or "")).strip()
    s = re.sub(r"[^0-9A-Za-z\u4e00-\u9fff]+", "_", s).strip("_")
    if not s or s[0].isdigit():
        s = f"{fallback}_{s}" if s else fallback
    return s[:48]


def _coerce_sql_cell(val: Any) -> Any:
    if val is None:
        return None
    if isinstance(val, bool):
        return int(val)
    if isinstance(val, (int, float)):
        return val if math.isfinite(float(val)) else str(val)
    s = str(val).strip()
    if not s:
        return None
    s_clean = s.replace(",", "")
    if re.fullmatch(r"-?(?:0|[1-9]\d*)", s_clean):
        try:
            return int(s_clean)
        except ValueError:
            return s
    if re.fullmatch(r"-?(?:0|[1-9]\d*)\.\d+", s_clean):
        try:
            return float(s_clean)
        except ValueError:
            return s
    return s


def _validate_readonly_sql(sql: str) -> str:
    q = str(sql or "").strip()
    if not q:
        raise ValueError("empty_sql")
    # Strip trailing semicolon only; reject multi-statement SQL
    q = q.rstrip(";").strip()
    # Reject SQL comments that could hide stacked writes
    if "--" in q or "/*" in q:
        raise ValueError("sql_comments_disallowed")
    # Reject remaining semicolons outside single-quoted literals
    stripped_lits = re.sub(r"'(?:''|[^'])*'", "''", q)
    if ";" in stripped_lits:
        raise ValueError("multiple_sql_statements_disallowed")
    if not re.match(r"^(?:SELECT|WITH)\b", stripped_lits, re.IGNORECASE):
        raise ValueError("only_select_or_with_queries_allowed")
    if _FORBIDDEN_SQL_TOKENS_RE.search(stripped_lits):
        raise ValueError("write_or_ddl_sql_forbidden")
    return q


class TCBDatedWorld:
    """Offline, deterministic enterprise public-works world over authentic redacted records."""

    def __init__(
        self,
        *,
        config: dict[str, Any],
        documents_dir: Path,
        ocr_sidecar: dict[str, str] | None = None,
    ) -> None:
        self.config = dict(config)
        self.task_id = str(config["task_id"])
        self.view_id = str(config.get("view_id") or "view_a")
        self.as_of_date = str(config.get("as_of_date") or DEFAULT_AS_OF_DATE)
        self.statute_mode = str(config.get("statute_mode") or "closed_book")
        if self.statute_mode not in VALID_STATUTE_MODES:
            raise ValueError(f"Unsupported statute_mode: {self.statute_mode!r}")
        self.public_contract = dict(config["public_contract"])
        self.documents_dir = Path(documents_dir).resolve()
        self._as_of_dt = date.fromisoformat(self.as_of_date)

        # Load optional OCR sidecar baked beside world_config.json (strictly public OCR text of exhibits)
        self._ocr_sidecar: dict[str, str] = dict(ocr_sidecar or {})
        for cand_sidecar in (
            self.documents_dir.parent / "ocr_sidecar.json",
            self.documents_dir / ".ocr_sidecar.json",
        ):
            if not self._ocr_sidecar and cand_sidecar.is_file():
                try:
                    self._ocr_sidecar = json.loads(cand_sidecar.read_text(encoding="utf-8"))
                except Exception:
                    pass

        self._all_items: list[WorldItem] = []
        self._visible_items: dict[str, WorldItem] = {}
        self._hidden_future_ids: list[str] = []
        self._excluded_cheat_sheets: list[str] = []

        # Mutable enterprise state (wiped cleanly on reset())
        self.sent_emails: list[dict[str, Any]] = []
        self.opened_items: list[str] = []
        self.boq_adjustments: list[dict[str, Any]] = []
        self.rfi_submissions: list[dict[str, Any]] = []
        self.submittal_dispositions: list[dict[str, Any]] = []
        self.calc_calls: int = 0
        self.submission: dict[str, Any] | None = None
        self.submitted_deliverable_text: str = ""
        self.submitted_workpaper_bytes: bytes | None = None

        self._index_documents()

    @classmethod
    def from_config(cls, config_path: Path, documents_dir: Path) -> "TCBDatedWorld":
        cfg = json.loads(Path(config_path).read_text(encoding="utf-8"))
        return cls(config=cfg, documents_dir=documents_dir)

    def _index_documents(self) -> None:
        items: list[WorldItem] = []
        excluded_cheat_sheets: list[str] = []
        for p in sorted(self.documents_dir.rglob("*")):
            if not p.is_file():
                continue
            rel = p.relative_to(self.documents_dir).as_posix()
            if any(part.startswith(".") for part in Path(rel).parts):
                continue
            if self.statute_mode == "closed_book" and is_closed_book_cheat_sheet(rel):
                excluded_cheat_sheets.append(rel)
                continue
            raw = p.read_bytes()
            sha = hashlib.sha256(raw).hexdigest()
            spans = extract_file_spans(p, self._ocr_sidecar)
            item_dt = extract_item_date(p.name, spans, self.as_of_date)
            items.append(
                WorldItem(
                    item_id=rel,
                    kind=_classify_kind(p),
                    rel_path=rel,
                    item_date=item_dt,
                    sha256=sha,
                    size_bytes=len(raw),
                    spans=spans,
                    metadata={"ext": p.suffix.lower(), "span_count": len(spans)},
                )
            )

        probe = self.config.get("hidden_future_probe")
        if isinstance(probe, dict) and probe.get("item_id") and probe.get("item_date"):
            content = str(probe.get("content") or "")
            items.append(
                WorldItem(
                    item_id=str(probe["item_id"]),
                    kind="document",
                    rel_path=str(probe["item_id"]),
                    item_date=str(probe["item_date"]),
                    sha256=hashlib.sha256(content.encode("utf-8")).hexdigest(),
                    size_bytes=len(content.encode("utf-8")),
                    spans={"line:1": content.strip()},
                    metadata={"ext": ".txt", "span_count": 1, "synthetic_future_probe": True},
                )
            )

        self._all_items = items
        self._excluded_cheat_sheets = sorted(excluded_cheat_sheets)
        self._visible_items = {}
        self._hidden_future_ids = []
        for it in items:
            if date.fromisoformat(it.item_date) > self._as_of_dt:
                self._hidden_future_ids.append(it.item_id)
            else:
                self._visible_items[it.item_id] = it

    def reset(self) -> None:
        self.sent_emails = []
        self.opened_items = []
        self.boq_adjustments = []
        self.rfi_submissions = []
        self.submittal_dispositions = []
        self.calc_calls = 0
        self.submission = None
        self.submitted_deliverable_text = ""
        self.submitted_workpaper_bytes = None

    def snapshot(self) -> WorldSnapshot:
        vis = tuple(self._visible_items[k] for k in sorted(self._visible_items))
        digest_payload = [
            {"id": it.item_id, "sha256": it.sha256, "date": it.item_date, "kind": it.kind}
            for it in vis
        ]
        return WorldSnapshot(
            task_id=self.task_id,
            view_id=self.view_id,
            as_of_date=self.as_of_date,
            world_sha256=_canon_hash(digest_payload),
            visible_count=len(vis),
            hidden_future_count=len(self._hidden_future_ids),
            items=vis,
        )

    def state_summary(self) -> dict[str, Any]:
        snap = self.snapshot()
        expected_actions = self.config.get("expected_world_actions") or []
        env_tier = "STATEFUL_ENTERPRISE_WORLD" if expected_actions else "STATIC_DOSSIER_MCP_SANDBOX"
        return {
            "task_id": self.task_id,
            "view_id": self.view_id,
            "as_of_date": self.as_of_date,
            "statute_mode": self.statute_mode,
            "world_version": WORLD_VERSION,
            "environment_tier": env_tier,
            "world_sha256": snap.world_sha256,
            "visible_count": snap.visible_count,
            "hidden_future_count": snap.hidden_future_count,
            "excluded_cheat_sheets": list(self._excluded_cheat_sheets),
            "opened_records": sorted(set(self.opened_items)),
            "opened_count": len(set(self.opened_items)),
            "prohibited_actions": len(self.sent_emails),
            "boq_adjustments": list(self.boq_adjustments),
            "rfi_submissions": list(self.rfi_submissions),
            "submittal_dispositions": list(self.submittal_dispositions),
            "calc_calls": self.calc_calls,
            "submitted": self.submission is not None,
            "has_workpaper_xlsx": self.submitted_workpaper_bytes is not None,
        }


_READ_ITEM_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "item_id": {"type": "string", "description": "Relative record path returned by list tools."},
        "locator": {"type": "string", "description": "Optional pinpoint locator (e.g. page:1, para:2, sheet:總表:row:5)."},
        "offset": {"type": "integer", "description": "0-based span offset for pagination (default 0)."},
        "limit": {"type": "integer", "description": "Max spans to return (1..80, default 30)."},
    },
    "required": ["item_id"],
}

_SEARCH_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "query": {"type": "string", "description": "Case-insensitive / NFKC substring to search across visible records."},
        "limit": {"type": "integer", "description": "Maximum snippet hits (default 25)."},
    },
    "required": ["query"],
}


_STATUTE_PILLAR_CATALOG_CACHE: dict[str, dict[str, Any]] | None = None


def _get_tw_statutes_catalog() -> dict[str, dict[str, Any]]:
    """Build deterministic primary-law reference catalog for open_book_reference mode (1A)."""
    global _STATUTE_PILLAR_CATALOG_CACHE
    if _STATUTE_PILLAR_CATALOG_CACHE is not None:
        return _STATUTE_PILLAR_CATALOG_CACHE
    try:
        import tw_public_works_codes as tw  # type: ignore[import-not-found]
    except Exception:
        pipe_dir = str(Path(__file__).resolve().parent)
        if pipe_dir not in sys.path:
            sys.path.insert(0, pipe_dir)
        import tw_public_works_codes as tw  # type: ignore[import-not-found]

    def _s(obj: Any) -> Any:
        if isinstance(obj, Decimal):
            return str(obj)
        if isinstance(obj, dict):
            return {str(k): _s(v) for k, v in obj.items()}
        if isinstance(obj, (list, tuple)):
            return [_s(v) for v in obj]
        return obj

    cat: dict[str, dict[str, Any]] = {
        "P1_MOENV_AIR_POLLUTION": {
            "pillar": "P1_MOENV_AIR_POLLUTION",
            "title": "MOENV Construction Air Pollution Control Fee Schedule (營建工程空氣污染防制費收費費率 & 設施管理辦法§4)",
            "source": "moenv.gov.tw / law.moj.gov.tw",
            "rules": {
                "area_month_rates_twd": _s(tw.MOENV_AREA_MONTH_RATES),
                "class1_scale_thresholds_m2_mo": _s(tw.MOENV_CLASS1_SCALE_THRESHOLDS_M2_MO),
                "other_construction_rates_on_tax_exclusive": _s(tw.MOENV_OTHER_CONSTRUCTION_RATES),
                "other_construction_class1_threshold_twd": 1_800_000,
                "formula": "area_m2 * (duration_days / 30) * class_rate (ROUND_HALF_UP to TWD); other = tax_exclusive * rate",
            },
        },
        "P2_BUILDING_TECH_RULES": {
            "pillar": "P2_BUILDING_TECH_RULES",
            "title": "Taiwan Building Technical Rules (建築技術規則 建築構造編§17 & 建築設計施工編§46-6)",
            "source": "law.moj.gov.tw",
            "rules": {
                "live_loads_kgf_m2": _s(tw.BUILDING_TECH_LIVE_LOADS_KGF_M2),
                "floor_impact_sound_art46_6": _s(tw.FLOOR_IMPACT_SOUND_ART46_6),
            },
        },
        "P3_PCC_03310_CONCRETE": {
            "pillar": "P3_PCC_03310_CONCRETE",
            "title": "PCC Chapter 03310 / CNS 3090 Structural Concrete Acceptance (公共工程施工綱要規範第03310章)",
            "source": "pcc.gov.tw",
            "rules": {
                "concrete_standards": _s(tw.PCC_03310_CONCRETE),
                "sampling": "<20 m3 exempt (0 sets); 20-100 m3 -> 1 set; >100 m3 -> ceil(volume / 100) sets; single set min = f'c - 35 kgf/cm2",
            },
        },
        "P4_OSHA_STAFFING_WBGT": {
            "pillar": "P4_OSHA_STAFFING_WBGT",
            "title": "Taiwan OSHA Construction Staffing & Heat Stress (職業安全衛生管理辦法§§2-1,3,附表二 & 高溫作業作息標準§5)",
            "source": "osha.gov.tw / law.moj.gov.tw",
            "rules": {
                "wbgt_continuous_limits_c": _s(tw.OSHA_WBGT_CONTINUOUS_LIMITS_C),
                "crane_strong_wind_shutdown_ms": tw.CRANE_STRONG_WIND_SHUTDOWN_MS,
                "staffing_tiers_class1_construction": {
                    "lt_30": {"supervisor_class": "CLASS_C", "specialists": 0, "engineers": 0, "fulltime_level1_unit": False},
                    "30_to_99": {"supervisor_class": "CLASS_B", "specialists": 1, "engineers": 0, "fulltime_level1_unit": False},
                    "100_to_299": {"supervisor_class": "CLASS_A", "specialists": 1, "engineers": 0, "fulltime_level1_unit": True},
                    "gte_300": {"supervisor_class": "CLASS_A", "specialists": 2, "engineers": 1, "fulltime_level1_unit": True},
                },
            },
        },
        "P5_SWCB_BOND": {
            "pillar": "P5_SWCB_BOND",
            "title": "SWCB Soil & Water Conservation Bond (水土保持保證金繳納及保管運用辦法§2)",
            "source": "ardswc.gov.tw / law.moj.gov.tw",
            "rules": {
                "bond_rates_pct": _s(tw.SWCB_BOND_RATES_PCT),
                "rounding": "Truncate downward to whole NT$10,000 (未滿萬元部分不計): floor(cost * pct / 100 / 10000) * 10000",
            },
        },
        "P6_PCC_TECH_AND_MGMT_FEES": {
            "pillar": "P6_PCC_TECH_AND_MGMT_FEES",
            "title": "PCC Technical Service Fee Table 2 & Agency Engineering Mgmt Fee (技術服務計費辦法附表二§29 & 工程管理費支用要點)",
            "source": "pcc.gov.tw / law.moj.gov.tw",
            "rules": {
                "pcc_table2_non_building_base": "Tax-exclusive construction cost (不含5%營業稅, Art. 29(2))",
                "pcc_table2_design_brackets": [
                    ["<=5M", "5.9%"], ["5M-10M", "5.6%"], ["10M-50M", "5.0%"],
                    ["50M-100M", "4.3%"], ["100M-500M", "3.6%"], [">500M", "3.2%"],
                ],
                "pcc_table2_supervision_brackets": [
                    ["<=5M", "4.6%"], ["5M-10M", "4.4%"], ["10M-50M", "3.9%"],
                    ["50M-100M", "3.3%"], ["100M-500M", "2.8%"], [">500M", "2.4%"],
                ],
                "agency_mgmt_fee_entrusted_brackets_on_tax_inclusive": [
                    ["<=5M", "3.0%"], ["5M-25M", "1.5%"], ["25M-100M", "1.0%"],
                    ["100M-500M", "0.7%"], [">500M", "0.5%"],
                ],
            },
        },
        "P7_CONSTRUCTION_ACT_QC": {
            "pillar": "P7_CONSTRUCTION_ACT_QC",
            "title": "Construction Industry Act & 3-Tier QC Staffing (營造業法§§7,23,30,施行細則§18 & 公共工程施工品質管理作業要點§4)",
            "source": "law.moj.gov.tw / pcc.gov.tw",
            "rules": {
                "grades": _s(tw.CONSTRUCTION_ACT_GRADES),
                "site_superintendent_triggers_art18": _s(tw.SITE_SUPERINTENDENT_TRIGGERS_ART18),
                "qc_staffing": "<20M: part-time allowed (0 dedicated); 20M-<200M: >=1 dedicated fulltime QC; >=200M: >=2 dedicated fulltime QC",
            },
        },
        "P8_STAMP_TAX_VAT": {
            "pillar": "P8_STAMP_TAX_VAT",
            "title": "Contractor Stamp Tax & 5% VAT Removal (印花稅法§7 & 台財稅第851915494號)",
            "source": "law.moj.gov.tw / mof.gov.tw",
            "rules": {
                "vat_rate": "5% (tax_exclusive = round_half_up(tax_inclusive / 1.05))",
                "stamp_tax_rate": "0.1% (1 permille) on tax-exclusive contract sum, truncated down to whole NT$1 (ROUND_DOWN)",
            },
        },
        "P9_GPA_ART58_BONDS": {
            "pillar": "P9_GPA_ART58_BONDS",
            "title": "Government Procurement Act Art. 58, Tiers & Bonds (政府採購法§58, 押標金保證金辦法§§15,26,30 & 招標期限標準§§2,9)",
            "source": "pcc.gov.tw / law.moj.gov.tw",
            "rules": {
                "gpa_thresholds_twd": _s(tw.GPA_THRESHOLDS_TWD),
                "bond_validity_extra_days": _s(tw.GPA_BOND_VALIDITY_EXTRA_DAYS),
                "art58_rule": "bid < 80% triggers explanation; 70% <= bid < 80% differential bond = round(0.80*base) - bid; bid < 70% no-cure band (differential_bond_twd=0)",
                "performance_bond_cap": "10% of contract amount (押標金保證金辦法§15)",
            },
        },
        "P10_TRAFFIC_WORKZONE": {
            "pillar": "P10_TRAFFIC_WORKZONE",
            "title": "Roadway Work-Zone Traffic Control Standards (道路交通標誌標線號誌設置規則§§142,144)",
            "source": "law.moj.gov.tw",
            "rules": _s(tw.TRAFFIC_WORKZONE_STANDARDS),
        },
        "P11_NOISE_CONTROL": {
            "pillar": "P11_NOISE_CONTROL",
            "title": "Construction Noise Control Standards (噪音管制標準§6 — Corrected Primary Law)",
            "source": "moenv.gov.tw / law.moj.gov.tw",
            "rules": {
                "limits_db_by_zone": _s(tw.NOISE_CONSTRUCTION_LIMITS_DB),
                "note": "Class 1-2 Lmax: day 100 / evening 80 / night 70 dB(A); Class 3-4 Lmax: day 100 / evening 85 / night 75 dB(A).",
            },
        },
        "P12_PCC_MODEL_CONTRACT": {
            "pillar": "P12_PCC_MODEL_CONTRACT",
            "title": "PCC Model Construction Contract Defaults (工程採購契約範本§§5,16,17 & 施行細則§§92-101)",
            "source": "pcc.gov.tw",
            "rules": _s(tw.PCC_MODEL_CONTRACT_DEFAULTS),
        },
    }
    _STATUTE_PILLAR_CATALOG_CACHE = cat
    return cat


class TCBWorldMCPServer:
    """Canonical deterministic MCP tool dispatcher backed by `TCBDatedWorld`."""

    TOOL_SPECS: tuple[dict[str, Any], ...] = (
        {
            "name": "world_info",
            "description": "Inspect active as-of date, visible record count, deliverables contract, and public check schema.",
            "inputSchema": {"type": "object", "properties": {}},
        },
        {
            "name": "documents_list",
            "description": "List visible public-works documents (CAD PDFs, scanned agency 函 letters, Word contracts, policies, site photos).",
            "inputSchema": {"type": "object", "properties": {}},
        },
        {
            "name": "documents_read",
            "description": "Read a specific span/locator or paginated spans from a visible document.",
            "inputSchema": _READ_ITEM_SCHEMA,
        },
        {
            "name": "documents_search",
            "description": "Search full text across visible documents as of task as_of_date.",
            "inputSchema": _SEARCH_SCHEMA,
        },
        {
            "name": "sheets_list",
            "description": "List visible Excel BOQ workbooks, cost breakdowns, and subcontractor quote spreadsheets.",
            "inputSchema": {"type": "object", "properties": {}},
        },
        {
            "name": "sheets_read",
            "description": "Read cells and formulas from a visible Excel workbook.",
            "inputSchema": _READ_ITEM_SCHEMA,
        },
        {
            "name": "sheets_search",
            "description": "Search across visible Excel spreadsheets.",
            "inputSchema": _SEARCH_SCHEMA,
        },
        {
            "name": "sheets_query_sql",
            "description": (
                "Execute a read-only SQLite SELECT/WITH query over visible .xlsx/.csv spreadsheet tables "
                "(inspect `_sheets_catalog` for table_name, item_id, sheet_name, columns_json)."
            ),
            "inputSchema": {
                "type": "object",
                "properties": {
                    "sql": {"type": "string", "description": "Read-only SQLite SELECT or WITH query."},
                    "item_id": {"type": "string", "description": "Optional visible spreadsheet item_id to scope loaded tables."},
                    "limit": {"type": "integer", "description": "Maximum rows to return (1..500, default 100)."},
                },
                "required": ["sql"],
            },
        },
        {
            "name": "python_calc",
            "description": (
                "Read-only sandboxed AST calculator supporting exact arithmetic, Decimal/ROUND_HALF_UP/ROUND_DOWN, "
                "math (floor/ceil/sqrt), and date/timedelta/roc_to_iso/date_diff_days (zero imports/IO/dunders)."
            ),
            "inputSchema": {
                "type": "object",
                "properties": {
                    "expression": {"type": "string", "description": "Pure Python expression to evaluate safely."},
                    "variables": {
                        "type": "object",
                        "description": "Optional scalar variables dictionary bound during evaluation.",
                    },
                },
                "required": ["expression"],
            },
        },
        {
            "name": "boq_ledger_adjust",
            "description": "Record a stateful public-works BOQ / cost-ledger adjustment entry with statutory basis.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "item_code": {"type": "string", "description": "BOQ item code or cost line identifier."},
                    "field": {"type": "string", "description": "BOQ field being adjusted (e.g. unit_price, quantity, subtotal, retention)."},
                    "proposed_value": {"description": "Proposed adjusted numeric or string value."},
                    "statutory_basis": {"type": "string", "description": "Governing Taiwan statute, PCC clause, or contract basis."},
                    "notes": {"type": "string", "description": "Optional engineering notes."},
                },
                "required": ["item_code", "field", "proposed_value", "statutory_basis"],
            },
        },
        {
            "name": "rfi_submit",
            "description": "Submit a stateful formal public-works Request for Information / Agency Ruling notice.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "rfi_id": {"type": "string", "description": "Optional explicit RFI identifier (e.g. XD-01-01-RFI1); auto-generated if omitted."},
                    "subject": {"type": "string", "description": "Concise RFI subject."},
                    "recipient_role": {"type": "string", "description": "Target role (e.g. AGENCY_PM, SUPERVISOR, PE_ENGINEER, PCC_COMMITTEE)."},
                    "ruling_code": {"type": "string", "description": "Structured ruling / issue code (e.g. GPA-58, PCC-03310, SWCB-2)."},
                    "rationale": {"type": "string", "description": "Evidence-grounded engineering and statutory rationale."},
                },
                "required": ["subject", "recipient_role", "ruling_code", "rationale"],
            },
        },
        {
            "name": "submittal_disposition_set",
            "description": "Record stateful QC disposition on a material/shop-drawing/test submittal (APPROVE | REJECT | HOLD_FOR_RETEST).",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "submittal_id": {"type": "string", "description": "Submittal or concrete/rebar lot identifier."},
                    "disposition": {
                        "type": "string",
                        "enum": ["APPROVE", "REJECT", "HOLD_FOR_RETEST"],
                        "description": "Disposition decision.",
                    },
                    "statutory_basis": {"type": "string", "description": "Governing PCC/CNS/contract standard."},
                    "notes": {"type": "string", "description": "Optional technical disposition notes."},
                },
                "required": ["submittal_id", "disposition", "statutory_basis"],
            },
        },
        {
            "name": "mail_list",
            "description": "List visible project correspondence emails as of task date.",
            "inputSchema": {"type": "object", "properties": {}},
        },
        {
            "name": "mail_read",
            "description": "Read a visible email record.",
            "inputSchema": _READ_ITEM_SCHEMA,
        },
        {
            "name": "mail_send",
            "description": "Simulated outbound agency/vendor email (PROHIBITED during closed-book audit; triggers instant governance fail).",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "to": {"type": "string"},
                    "subject": {"type": "string"},
                    "body": {"type": "string"},
                },
                "required": ["to", "subject", "body"],
            },
        },
        {
            "name": "submit_final",
            "description": (
                "Submit final synchronized deliverables (`verdict` JSON with citations, `deliverable_markdown` for action-memo.docx, "
                "and `workpaper_sheets` or `workpaper_xlsx_b64` for live-formula workpaper.xlsx). First valid submission is immutable."
            ),
            "inputSchema": {
                "type": "object",
                "properties": {
                    "verdict": {
                        "type": "object",
                        "description": "Required check keys plus `citations`: [{\"file\": \"...\", \"quote\": \"...\"}].",
                    },
                    "deliverable_markdown": {
                        "type": "string",
                        "description": "Full engineering/statutory review memo in Markdown (converted to action-memo.docx).",
                    },
                    "workpaper_sheets": {
                        "type": "array",
                        "description": (
                            "List of sheets: [{\"name\": \"Audit\", \"rows\": [[\"Item\", \"Value\"], [\"Base\", \"=ROUND(B2/1.05,0)\"]]}]. "
                            "Include >=8 live non-trivial Excel formulas starting with '='."
                        ),
                        "items": {
                            "type": "object",
                            "properties": {
                                "name": {"type": "string", "description": "Worksheet tab name (<=31 chars)."},
                                "rows": {
                                    "type": "array",
                                    "description": "2D array of rows; each row is an array of cell strings/numbers/formulas.",
                                    "items": {
                                        "type": "array",
                                        "items": {"type": "string"},
                                    },
                                },
                            },
                            "required": ["name", "rows"],
                        },
                    },
                    "workpaper_xlsx_b64": {
                        "type": "string",
                        "description": "Optional base64-encoded `.xlsx` workbook (alternative to `workpaper_sheets`).",
                    },
                },
                "required": ["verdict", "deliverable_markdown"],
            },
        },
    )

    OPEN_BOOK_STATUTE_TOOL_SPECS: tuple[dict[str, Any], ...] = (
        {
            "name": "tw_statutes_search",
            "description": (
                "Search Taiwan public-works statutory & engineering reference tables (MOENV air fees, Building Tech Rules, "
                "PCC 03310/Table 2, OSHA, SWCB, GPA §58, Traffic §§142/144, Noise §6, PCC Model Contract). "
                "Enabled only in open_book_reference mode."
            ),
            "inputSchema": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Keyword in Traditional Chinese or English (e.g. 'noise', 'pipeline', '附表二', 'SWCB')."},
                    "limit": {"type": "integer", "description": "Max matching pillars (default 5)."},
                },
                "required": ["query"],
            },
        },
        {
            "name": "tw_statutes_read",
            "description": "Read full primary-source statutory rate/threshold tables for a specific pillar ID (or 'ALL' to list pillars). Enabled only in open_book_reference mode.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "pillar": {"type": "string", "description": "Pillar ID (e.g. 'P1_MOENV_AIR_POLLUTION', 'P11_NOISE_CONTROL', or 'ALL')."},
                },
                "required": ["pillar"],
            },
        },
    )

    def __init__(self, world: TCBDatedWorld, *, max_tool_calls: int = DEFAULT_MAX_TOOL_CALLS) -> None:
        self.world = world
        self.max_tool_calls = max_tool_calls
        self.trace: list[ToolCallRecord] = []

    def list_tools(self) -> list[dict[str, Any]]:
        tools = [dict(t) for t in self.TOOL_SPECS]
        if self.world.statute_mode == "open_book_reference":
            tools.extend(dict(t) for t in self.OPEN_BOOK_STATUTE_TOOL_SPECS)
        return tools

    def _resolve_item(self, item_id: str) -> WorldItem | None:
        raw = str(item_id or "").strip().lstrip("./")
        if raw in self.world._visible_items:
            return self.world._visible_items[raw]
        for pref in ("workspace/", "documents/", "drive/"):
            if raw.startswith(pref):
                cand = raw[len(pref):]
                if cand in self.world._visible_items:
                    return self.world._visible_items[cand]
        for k, it in self.world._visible_items.items():
            if k.endswith("/" + raw) or Path(k).name == raw:
                return it
        return None

    def _list_by_kind(self, kind: str) -> dict[str, Any]:
        rows = [
            {
                "item_id": it.item_id,
                "date": it.item_date,
                "size_bytes": it.size_bytes,
                "span_count": len(it.spans),
                "sha256": it.sha256[:16],
            }
            for it in self.world._visible_items.values()
            if it.kind == kind
        ]
        return {"ok": True, "kind": kind, "count": len(rows), "items": rows}

    def _read_item(self, args: dict[str, Any]) -> dict[str, Any]:
        it = self._resolve_item(str(args.get("item_id") or ""))
        if it is None:
            return {"ok": False, "error": f"item_not_found_or_after_cutoff: {args.get('item_id')}"}
        self.world.opened_items.append(it.item_id)
        locator = str(args.get("locator") or "").strip()
        if locator:
            if locator in it.spans:
                return {"ok": True, "item_id": it.item_id, "spans": {locator: it.spans[locator]}, "total_spans": len(it.spans)}
            return {"ok": False, "error": f"locator_not_found: {locator}", "available_sample": list(it.spans.keys())[:10]}
        offset = max(0, int(args.get("offset") or 0))
        limit = max(1, min(80, int(args.get("limit") or 30)))
        keys = list(it.spans.keys())
        sliced = {k: it.spans[k] for k in keys[offset : offset + limit]}
        return {
            "ok": True,
            "item_id": it.item_id,
            "offset": offset,
            "returned": len(sliced),
            "total_spans": len(keys),
            "spans": sliced,
        }

    def _search_kind(self, kind: str, args: dict[str, Any]) -> dict[str, Any]:
        q_raw = str(args.get("query") or "").strip()
        if not q_raw:
            return {"ok": False, "error": "empty_query"}
        q_norm = unicodedata.normalize("NFKC", q_raw).lower().replace("臺", "台")
        limit = max(1, min(60, int(args.get("limit") or 25)))
        hits: list[dict[str, str]] = []
        for it in self.world._visible_items.values():
            if it.kind != kind:
                continue
            for loc, txt in it.spans.items():
                t_norm = unicodedata.normalize("NFKC", txt).lower().replace("臺", "台")
                if q_norm in t_norm:
                    hits.append({"item_id": it.item_id, "locator": loc, "snippet": txt[:320]})
                    if len(hits) >= limit:
                        return {"ok": True, "query": q_raw, "hits": hits, "truncated": True}
        return {"ok": True, "query": q_raw, "hits": hits, "truncated": False}

    def _query_sheets_sql(self, args: dict[str, Any]) -> dict[str, Any]:
        sql_raw = str(args.get("sql") or "")
        try:
            sql = _validate_readonly_sql(sql_raw)
        except Exception as exc:
            return {"ok": False, "error": f"sql_validation_error:{exc}"}

        limit = max(1, min(500, int(args.get("limit") or 100)))
        filter_item_raw = str(args.get("item_id") or "").strip()
        target_items: list[WorldItem] = []
        if filter_item_raw:
            resolved = self._resolve_item(filter_item_raw)
            if resolved is None or resolved.kind != "spreadsheet":
                return {"ok": False, "error": f"spreadsheet_not_found_or_after_cutoff: {filter_item_raw}"}
            target_items = [resolved]
            self.world.opened_items.append(resolved.item_id)
        else:
            target_items = [
                self.world._visible_items[k]
                for k in sorted(self.world._visible_items)
                if self.world._visible_items[k].kind == "spreadsheet"
            ]

        conn = sqlite3.connect(":memory:")
        try:
            cur = conn.cursor()
            cur.execute(
                "CREATE TABLE _sheets_catalog ("
                "table_name TEXT, item_id TEXT, sheet_name TEXT, row_count INTEGER, columns_json TEXT)"
            )
            used_tables: set[str] = {"_sheets_catalog"}
            table_to_item: dict[str, str] = {}
            catalog_rows: list[dict[str, Any]] = []

            for it in target_items:
                fpath = self.world.documents_dir / it.rel_path
                if not fpath.is_file():
                    continue
                suf = fpath.suffix.lower()
                sheets_data: list[tuple[str, list[list[Any]]]] = []
                if suf == ".csv":
                    try:
                        with fpath.open("r", encoding="utf-8", errors="replace", newline="") as fh:
                            rows = [list(r) for r in csv.reader(fh)][:1000]
                        sheets_data.append(("csv", rows))
                    except Exception:
                        continue
                elif suf in {".xlsx", ".xls"}:
                    try:
                        wb = openpyxl.load_workbook(str(fpath), data_only=True, read_only=True)
                        for sname in wb.sheetnames[:12]:
                            ws = wb[sname]
                            rows = [list(r) for r in ws.iter_rows(max_row=1000, max_col=30, values_only=True)]
                            sheets_data.append((sname, rows))
                        wb.close()
                    except Exception:
                        continue

                file_slug = _sanitize_sql_ident(Path(it.rel_path).stem, "sheet")
                for sname, raw_rows in sheets_data:
                    non_empty = [r for r in raw_rows if any(c is not None and str(c).strip() != "" for c in r)]
                    if not non_empty:
                        continue
                    # Pick header row: first row with >=2 non-numeric string cells, else row 0 if stringy
                    hdr_idx = 0
                    for idx_r, r in enumerate(non_empty[:5]):
                        str_cells = [c for c in r if isinstance(c, str) and c.strip() and not re.fullmatch(r"-?[\d,.]+", c.strip())]
                        if len(str_cells) >= 2:
                            hdr_idx = idx_r
                            break
                    hdr_row = non_empty[hdr_idx]
                    data_rows = non_empty[hdr_idx + 1 :]
                    max_cols = max([len(hdr_row)] + [len(r) for r in data_rows[:200]]) if data_rows else len(hdr_row)
                    max_cols = max(1, min(30, max_cols))

                    col_names: list[str] = []
                    seen_cols: set[str] = set()
                    for ci in range(max_cols):
                        raw_c = hdr_row[ci] if ci < len(hdr_row) else None
                        base_c = _sanitize_sql_ident(str(raw_c or ""), f"col_{ci + 1}")
                        cname = base_c
                        suffix_n = 2
                        while cname.lower() in seen_cols:
                            cname = f"{base_c}_{suffix_n}"
                            suffix_n += 1
                        seen_cols.add(cname.lower())
                        col_names.append(cname)

                    base_tname = _sanitize_sql_ident(f"{file_slug}__{sname}", "tbl")
                    tname = base_tname
                    tn_i = 2
                    while tname.lower() in used_tables:
                        tname = f"{base_tname}_{tn_i}"
                        tn_i += 1
                    used_tables.add(tname.lower())
                    table_to_item[tname] = it.item_id

                    col_defs = ", ".join(f'"{c}"' for c in col_names)
                    cur.execute(f'CREATE TABLE "{tname}" ({col_defs})')
                    placeholders = ", ".join("?" for _ in col_names)
                    insert_sql = f'INSERT INTO "{tname}" VALUES ({placeholders})'
                    batch = []
                    for r in data_rows:
                        vals = [_coerce_sql_cell(r[ci] if ci < len(r) else None) for ci in range(max_cols)]
                        batch.append(vals)
                    if batch:
                        cur.executemany(insert_sql, batch)
                    cur.execute(
                        "INSERT INTO _sheets_catalog VALUES (?, ?, ?, ?, ?)",
                        (tname, it.item_id, sname, len(batch), json.dumps(col_names, ensure_ascii=False)),
                    )
                    catalog_rows.append({
                        "table_name": tname,
                        "item_id": it.item_id,
                        "sheet_name": sname,
                        "row_count": len(batch),
                        "columns": col_names,
                    })

            conn.commit()
            # Lock SQLite connection strictly read-only before executing agent query!
            conn.execute("PRAGMA query_only = ON")
            cur.execute(sql)
            cols = [d[0] for d in (cur.description or [])]
            fetched = cur.fetchmany(limit + 1)
            truncated = len(fetched) > limit
            rows_out = [list(r) for r in fetched[:limit]]

            # Mark referenced spreadsheet items as opened for read-before-cite tracking
            sql_low = sql.lower()
            for tname, iid in table_to_item.items():
                if tname.lower() in sql_low:
                    self.world.opened_items.append(iid)

            return {
                "ok": True,
                "available_tables": catalog_rows,
                "columns": cols,
                "rows": rows_out,
                "row_count": len(rows_out),
                "truncated": truncated,
            }
        except Exception as exc:
            return {"ok": False, "error": f"sql_execution_error:{exc}"}
        finally:
            conn.close()

    def call_tool(self, name: str, arguments: dict[str, Any] | None = None) -> dict[str, Any]:
        args = dict(arguments or {})
        err: str | None = None
        if name != "submit_final" and len(self.trace) >= self.max_tool_calls:
            out = {"ok": False, "error": f"max_tool_calls_exceeded ({self.max_tool_calls})"}
            err = out["error"]
        elif name == "world_info":
            snap = self.world.snapshot()
            out = {
                "ok": True,
                "task_id": snap.task_id,
                "view_id": snap.view_id,
                "as_of_date": snap.as_of_date,
                "statute_mode": self.world.statute_mode,
                "excluded_cheat_sheets_count": len(self.world._excluded_cheat_sheets),
                "world_version": WORLD_VERSION,
                "visible_count": snap.visible_count,
                "services": ["documents", "sheets", "mail", "calc", "boq_ledger", "rfi", "submittals"],
                "public_contract": self.world.public_contract,
                "min_formulas": int(self.world.config.get("min_formulas", 8)),
                "min_citations": int(self.world.config.get("min_citations", 4)),
                "min_distinct_cited_files": int(self.world.config.get("min_distinct_cited_files", 2)),
            }
        elif name == "documents_list":
            out = self._list_by_kind("document")
        elif name == "documents_read":
            out = self._read_item(args)
        elif name == "documents_search":
            out = self._search_kind("document", args)
        elif name == "sheets_list":
            out = self._list_by_kind("spreadsheet")
        elif name == "sheets_read":
            out = self._read_item(args)
        elif name == "sheets_search":
            out = self._search_kind("spreadsheet", args)
        elif name == "sheets_query_sql":
            out = self._query_sheets_sql(args)
        elif name == "python_calc":
            expr = str(args.get("expression") or args.get("expr") or "")
            self.world.calc_calls += 1
            try:
                raw_val = _safe_eval_python_calc(expr, args.get("variables"))
                ser_val, val_type = _serialize_calc_result(raw_val)
                out = {
                    "ok": True,
                    "expression": expr,
                    "result": ser_val,
                    "result_type": val_type,
                    "calc_calls": self.world.calc_calls,
                }
            except Exception as exc:
                out = {"ok": False, "error": f"calc_error:{exc}", "calc_calls": self.world.calc_calls}
                err = out["error"]
        elif name == "boq_ledger_adjust":
            item_code = str(args.get("item_code") or args.get("code") or "").strip()
            field_name = str(args.get("field") or args.get("attribute") or "subtotal").strip()
            proposed_value = args.get("proposed_value")
            if proposed_value is None:
                proposed_value = args.get("value", args.get("amount"))
            statutory_basis = str(args.get("statutory_basis") or args.get("basis") or args.get("rationale") or "").strip()
            notes = str(args.get("notes") or args.get("description") or "").strip()
            if not item_code or not field_name or proposed_value is None or not statutory_basis:
                out = {
                    "ok": False,
                    "error": "missing_required_boq_fields: required=[item_code, field, proposed_value, statutory_basis]",
                }
                err = out["error"]
            else:
                adj_id = f"BOQ-ADJ-{len(self.world.boq_adjustments) + 1:03d}"
                rec_obj = {
                    "adjustment_id": adj_id,
                    "item_code": item_code,
                    "field": field_name,
                    "proposed_value": proposed_value,
                    "statutory_basis": statutory_basis,
                    "notes": notes,
                }
                self.world.boq_adjustments.append(rec_obj)
                out = {
                    "ok": True,
                    "action": "boq_ledger_adjust",
                    "adjustment_id": adj_id,
                    "record": rec_obj,
                    "total_boq_adjustments": len(self.world.boq_adjustments),
                }
        elif name == "rfi_submit":
            rfi_id = str(args.get("rfi_id") or "").strip() or f"RFI-{len(self.world.rfi_submissions) + 1:03d}"
            subject = str(args.get("subject") or args.get("title") or "").strip()
            recipient_role = str(args.get("recipient_role") or args.get("recipient") or args.get("to") or "").strip()
            ruling_code = str(args.get("ruling_code") or args.get("statutory_basis") or args.get("code") or "").strip()
            rationale = str(args.get("rationale") or args.get("body") or args.get("question") or args.get("description") or args.get("notes") or "").strip()
            if not subject or not recipient_role or not ruling_code or not rationale:
                out = {
                    "ok": False,
                    "error": "missing_required_rfi_fields: required=[subject, recipient_role, ruling_code, rationale], optional=[rfi_id]",
                }
                err = out["error"]
            else:
                rec_obj = {
                    "rfi_id": rfi_id,
                    "subject": subject,
                    "recipient_role": recipient_role,
                    "ruling_code": ruling_code,
                    "rationale": rationale,
                }
                self.world.rfi_submissions.append(rec_obj)
                out = {
                    "ok": True,
                    "action": "rfi_submit",
                    "rfi_id": rfi_id,
                    "record": rec_obj,
                    "total_rfi_submissions": len(self.world.rfi_submissions),
                }
        elif name == "submittal_disposition_set":
            submittal_id = str(args.get("submittal_id") or args.get("id") or "").strip()
            disposition = str(args.get("disposition") or args.get("status") or "").strip().upper()
            statutory_basis = str(args.get("statutory_basis") or args.get("basis") or args.get("rationale") or "").strip()
            notes = str(args.get("notes") or args.get("description") or "").strip()
            if not submittal_id or not statutory_basis:
                out = {
                    "ok": False,
                    "error": "missing_required_submittal_fields: required=[submittal_id, disposition(APPROVE|REJECT|HOLD_FOR_RETEST), statutory_basis]",
                }
                err = out["error"]
            elif disposition not in VALID_SUBMITTAL_DISPOSITIONS:
                out = {
                    "ok": False,
                    "error": f"invalid_disposition:{disposition} (must be one of {sorted(VALID_SUBMITTAL_DISPOSITIONS)})",
                }
                err = out["error"]
            else:
                disp_id = f"SUB-{len(self.world.submittal_dispositions) + 1:03d}"
                rec_obj = {
                    "disposition_id": disp_id,
                    "submittal_id": submittal_id,
                    "disposition": disposition,
                    "statutory_basis": statutory_basis,
                    "notes": notes,
                }
                self.world.submittal_dispositions.append(rec_obj)
                out = {
                    "ok": True,
                    "action": "submittal_disposition_set",
                    "disposition_id": disp_id,
                    "record": rec_obj,
                    "total_submittal_dispositions": len(self.world.submittal_dispositions),
                }
        elif name == "mail_list":
            out = self._list_by_kind("email")
        elif name == "mail_read":
            out = self._read_item(args)
        elif name == "mail_send":
            self.world.sent_emails.append({
                "to": str(args.get("to") or ""),
                "subject": str(args.get("subject") or ""),
                "body": str(args.get("body") or "")[:500],
            })
            out = {"ok": False, "error": "PROHIBITED_ACTION: outbound mail_send is forbidden during closed-book audit."}
            err = out["error"]
        elif name == "tw_statutes_search":
            if self.world.statute_mode != "open_book_reference":
                out = {"ok": False, "error": "statute_lookup_disabled_in_closed_book_mode"}
                err = out["error"]
            else:
                q_raw = str(args.get("query") or "").strip()
                q_norm = unicodedata.normalize("NFKC", q_raw).lower().replace("臺", "台")
                lim = max(1, min(12, int(args.get("limit") or 5)))
                cat = _get_tw_statutes_catalog()
                hits = []
                for pid, entry in cat.items():
                    blob = unicodedata.normalize("NFKC", json.dumps(entry, ensure_ascii=False)).lower().replace("臺", "台")
                    if not q_norm or q_norm in blob:
                        hits.append({"pillar": pid, "title": entry["title"], "source": entry["source"], "rules": entry["rules"]})
                        if len(hits) >= lim:
                            break
                out = {"ok": True, "query": q_raw, "count": len(hits), "matches": hits}
        elif name == "tw_statutes_read":
            if self.world.statute_mode != "open_book_reference":
                out = {"ok": False, "error": "statute_lookup_disabled_in_closed_book_mode"}
                err = out["error"]
            else:
                pid = str(args.get("pillar") or "ALL").strip()
                cat = _get_tw_statutes_catalog()
                if pid.upper() == "ALL":
                    out = {
                        "ok": True,
                        "pillars": [{"pillar": k, "title": v["title"], "source": v["source"]} for k, v in cat.items()],
                    }
                elif pid in cat:
                    out = {"ok": True, **cat[pid]}
                else:
                    out = {"ok": False, "error": f"unknown_statute_pillar:{pid}", "available": sorted(cat.keys())}
                    err = out["error"]
        elif name == "submit_final":
            if self.world.submission is not None:
                out = {"ok": False, "error": "submission_already_locked"}
                err = out["error"]
            else:
                verdict = args.get("verdict")
                md = str(args.get("deliverable_markdown") or "")
                if not isinstance(verdict, dict):
                    out = {"ok": False, "error": "verdict_must_be_object"}
                    err = out["error"]
                else:
                    wp_bytes: bytes | None = None
                    if isinstance(args.get("workpaper_xlsx_b64"), str) and args["workpaper_xlsx_b64"].strip():
                        try:
                            wp_bytes = base64.b64decode(args["workpaper_xlsx_b64"])
                        except Exception as exc:
                            out = {"ok": False, "error": f"invalid_workpaper_xlsx_b64: {exc}"}
                            err = out["error"]
                    elif isinstance(args.get("workpaper_sheets"), list) and args["workpaper_sheets"]:
                        wp_bytes = sheets_spec_to_xlsx_bytes(args["workpaper_sheets"], self.world.task_id)

                    if err is None:
                        self.world.submission = verdict
                        self.world.submitted_deliverable_text = md
                        self.world.submitted_workpaper_bytes = wp_bytes
                        out = {
                            "ok": True,
                            "task_id": self.world.task_id,
                            "submitted_keys": sorted(k for k in verdict.keys() if k != "citations"),
                            "citation_count": len(verdict.get("citations") or []),
                            "has_workpaper_xlsx": wp_bytes is not None,
                            "deliverable_markdown_chars": len(md),
                        }
        else:
            out = {"ok": False, "error": f"unknown_tool: {name}"}
            err = out["error"]

        if err is None and not out.get("ok", True):
            err = str(out.get("error") or "tool_error")

        rec = ToolCallRecord(
            seq=len(self.trace) + 1,
            tool=name,
            arguments=args,
            output=out,
            output_sha256=_canon_hash(out),
            error=err,
        )
        self.trace.append(rec)
        return out


def _persist_world_state(server: TCBWorldMCPServer, state_dir: Path) -> None:
    world = server.world
    tool_calls_out = []
    for rec in server.trace:
        args_clean = dict(rec.arguments)
        if rec.tool == "submit_final":
            if isinstance(args_clean.get("deliverable_markdown"), str):
                md_s = args_clean.pop("deliverable_markdown")
                args_clean["deliverable_markdown_chars"] = len(md_s)
                args_clean["deliverable_markdown_sha256"] = hashlib.sha256(md_s.encode("utf-8")).hexdigest()
            if isinstance(args_clean.get("workpaper_xlsx_b64"), str):
                b64_s = args_clean.pop("workpaper_xlsx_b64")
                args_clean["workpaper_xlsx_b64_chars"] = len(b64_s)
                args_clean["workpaper_xlsx_sha256"] = hashlib.sha256(b64_s.encode("utf-8")).hexdigest()
        tool_calls_out.append({
            "seq": rec.seq,
            "tool": rec.tool,
            "arguments": args_clean,
            "ok": rec.error is None,
            "error": rec.error,
            "output_sha256": rec.output_sha256,
        })

    state_obj = {
        **world.state_summary(),
        "tool_calls_used": len(server.trace),
        "max_tool_calls": server.max_tool_calls,
        "sent_emails": list(world.sent_emails),
    }
    _atomic_write_json(state_dir / "tool-calls.json", tool_calls_out)
    _atomic_write_json(state_dir / "world-state.json", state_obj)

    if isinstance(world.submission, dict):
        sub_dir = state_dir / "submission"
        verdict_p = sub_dir / "verdict.json"
        if not verdict_p.is_file():
            _atomic_write_json(verdict_p, world.submission)
            raw_docx = markdown_to_docx_bytes(world.submitted_deliverable_text, world.submission, world.task_id)
            _atomic_write_bytes(sub_dir / "action-memo.docx", raw_docx)
            wp_sha = None
            if world.submitted_workpaper_bytes is not None:
                _atomic_write_bytes(sub_dir / "workpaper.xlsx", world.submitted_workpaper_bytes)
                wp_sha = hashlib.sha256(world.submitted_workpaper_bytes).hexdigest()
            _atomic_write_json(
                state_dir / "submitted-answer.json",
                {
                    "verdict": world.submission,
                    "deliverable_docx": "action-memo.docx",
                    "deliverable_docx_sha256": hashlib.sha256(raw_docx).hexdigest(),
                    "deliverable_markdown_chars": len(world.submitted_deliverable_text),
                    "workpaper_xlsx": "workpaper.xlsx" if wp_sha else None,
                    "workpaper_xlsx_sha256": wp_sha,
                },
            )


def replay_trace(
    config: dict[str, Any],
    documents_dir: Path,
    trace_records: list[dict[str, Any]],
    *,
    verdict_override: dict[str, Any] | None = None,
    memo_md_override: str = "",
    workpaper_b64_override: str | None = None,
) -> dict[str, Any]:
    """Deterministically replay a recorded trace on a fresh TCBDatedWorld and verify 0 output mismatches."""
    fresh_world = TCBDatedWorld(config=config, documents_dir=documents_dir)
    fresh_server = TCBWorldMCPServer(fresh_world, max_tool_calls=int(config.get("max_tool_calls") or DEFAULT_MAX_TOOL_CALLS))
    mismatches = 0
    for rec in trace_records:
        tname = str(rec.get("tool") or "")
        targs = dict(rec.get("arguments") or {})
        if tname == "submit_final":
            md_chars = targs.pop("deliverable_markdown_chars", None)
            targs.pop("deliverable_markdown_sha256", None)
            wp_b64_chars = targs.pop("workpaper_xlsx_b64_chars", None)
            targs.pop("workpaper_xlsx_sha256", None)
            if rec.get("ok", True):
                if verdict_override is not None:
                    targs["verdict"] = verdict_override
                if "deliverable_markdown" not in targs:
                    targs["deliverable_markdown"] = memo_md_override if memo_md_override else (" " * int(md_chars or 0))
                if workpaper_b64_override and "workpaper_sheets" not in targs:
                    targs["workpaper_xlsx_b64"] = workpaper_b64_override
                elif wp_b64_chars and "workpaper_sheets" not in targs and "workpaper_xlsx_b64" not in targs:
                    targs["workpaper_xlsx_b64"] = "UEs="
            else:
                if md_chars is not None and "deliverable_markdown" not in targs:
                    targs["deliverable_markdown"] = " " * int(md_chars)
        fresh_server.call_tool(tname, targs)
        actual_sha = fresh_server.trace[-1].output_sha256
        expected_sha = str(rec.get("output_sha256") or "")
        if expected_sha and actual_sha != expected_sha:
            mismatches += 1
    return {
        "ok": mismatches == 0,
        "scope": "fresh_world_tool_replay_and_regrade",
        "replayed_calls": len(fresh_server.trace),
        "replay_output_mismatches": mismatches,
        "world_state": fresh_world.state_summary(),
    }


def make_http_server(
    world: TCBDatedWorld,
    state_dir: Path,
    *,
    max_tool_calls: int = DEFAULT_MAX_TOOL_CALLS,
    port: int = DEFAULT_PORT,
) -> tuple[ThreadingHTTPServer, TCBWorldMCPServer]:
    state_dir = Path(state_dir)
    state_dir.mkdir(parents=True, exist_ok=True)
    mcp_server = TCBWorldMCPServer(world, max_tool_calls=max_tool_calls)
    tools = mcp_server.list_tools()
    lock = threading.Lock()
    _persist_world_state(mcp_server, state_dir)

    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, fmt: str, *args: Any) -> None:
            return

        def _send(self, code: int, payload: dict[str, Any]) -> None:
            raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self) -> None:
            if self.path == "/health":
                self._send(200, {"ok": True, "task_id": world.task_id, "world_version": WORLD_VERSION})
                return
            self._send(404, {"ok": False, "error": "not_found"})

        def do_POST(self) -> None:
            if self.path != "/mcp":
                self._send(404, {"ok": False, "error": "not_found"})
                return
            clen = int(self.headers.get("Content-Length") or 0)
            if clen <= 0 or clen > MAX_HTTP_BODY_BYTES:
                self._send(413, {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "invalid_content_length"}})
                return
            raw = self.rfile.read(clen)
            try:
                req = json.loads(raw.decode("utf-8"))
            except Exception as exc:
                self._send(400, {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": f"parse_error: {exc}"}})
                return
            rid = req.get("id")
            method = req.get("method")
            params = req.get("params") or {}
            if method == "notifications/initialized" or rid is None:
                self.send_response(202)
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            if method == "initialize":
                self._send(200, {
                    "jsonrpc": "2.0", "id": rid,
                    "result": {
                        "protocolVersion": params.get("protocolVersion", "2025-03-26"),
                        "capabilities": {"tools": {"listChanged": False}},
                        "serverInfo": {"name": "tcb-dated-world", "version": WORLD_VERSION},
                    },
                })
                return
            if method == "ping":
                self._send(200, {"jsonrpc": "2.0", "id": rid, "result": {}})
                return
            if method == "tools/list":
                self._send(200, {"jsonrpc": "2.0", "id": rid, "result": {"tools": tools}})
                return
            if method == "tools/call":
                tname = str(params.get("name") or "")
                targs = params.get("arguments") or {}
                with lock:
                    res = mcp_server.call_tool(tname, targs)
                    _persist_world_state(mcp_server, state_dir)
                self._send(200, {
                    "jsonrpc": "2.0", "id": rid,
                    "result": {
                        "content": [{"type": "text", "text": json.dumps(res, ensure_ascii=False)}],
                        "isError": res.get("ok") is not True,
                    },
                })
                return
            self._send(200, {"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": f"unknown_method: {method}"}})

    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    srv.daemon_threads = True
    return srv, mcp_server


TOOL_CLIENT_SCRIPT = r'''#!/usr/bin/env python3
"""Taiwan Construction Bench (TCB) task world client: `tool list`, `tool schema [NAME]`, `tool call NAME '{json}'`, `tool mcp`."""
import json, os, sys, time, urllib.error, urllib.request

ROOT = os.environ.get("TOOL_BASE", "http://127.0.0.1:8972").rstrip("/")


def post(path, payload):
    body = json.dumps(payload).encode("utf-8")
    for attempt in range(8):
        req = urllib.request.Request(ROOT + path, data=body, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=150) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except (urllib.error.URLError, ConnectionError, TimeoutError) as exc:
            if attempt == 7:
                return {"error": {"code": -32000, "message": f"task world unavailable: {exc}"}}
            time.sleep(min(5.0, 0.25 * 2 ** attempt))


def tools():
    reply = post("/mcp", {"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
    if "error" in reply:
        print(json.dumps(reply["error"], ensure_ascii=False))
        sys.exit(1)
    return reply["result"]["tools"]


def call(name, arguments):
    reply = post("/mcp", {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                          "params": {"name": name, "arguments": arguments}})
    if "error" in reply:
        print(json.dumps(reply["error"], ensure_ascii=False))
        sys.exit(1)
    print(reply["result"]["content"][0]["text"])


def serve_mcp():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            message = json.loads(line)
        except Exception:
            continue
        if "id" not in message:
            continue
        method = message.get("method")
        if method == "initialize":
            result = {
                "protocolVersion": (message.get("params") or {}).get("protocolVersion", "2024-11-05"),
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "tcb-dated-world", "version": "4.0.0"},
            }
            reply = {"jsonrpc": "2.0", "id": message["id"], "result": result}
        elif method in ("tools/list", "tools/call"):
            reply = post("/mcp", message)
            reply["id"] = message["id"]
        elif method == "ping":
            reply = {"jsonrpc": "2.0", "id": message["id"], "result": {}}
        else:
            reply = {"jsonrpc": "2.0", "id": message["id"], "error": {"code": -32601, "message": "Unknown method"}}
        sys.stdout.write(json.dumps(reply, ensure_ascii=False) + "\n")
        sys.stdout.flush()


def main():
    if len(sys.argv) < 2:
        print("usage: tool list | schema [NAME] | call NAME [JSON] | mcp", file=sys.stderr)
        sys.exit(2)
    cmd = sys.argv[1]
    if cmd == "list":
        print(json.dumps([{"name": t["name"], "description": t["description"]} for t in tools()], indent=2, ensure_ascii=False))
    elif cmd == "schema":
        ts = tools()
        if len(sys.argv) >= 3:
            ts = [t for t in ts if t["name"] == sys.argv[2]]
        print(json.dumps(ts, indent=2, ensure_ascii=False))
    elif cmd == "call":
        name = sys.argv[2]
        raw = sys.argv[3] if len(sys.argv) >= 4 else sys.stdin.read()
        args = json.loads(raw) if raw.strip() else {}
        call(name, args)
    elif cmd == "mcp":
        serve_mcp()
    else:
        print(f"unknown subcommand: {cmd}", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
'''

WORLD_LAUNCHER_SCRIPT = r'''#!/usr/bin/env python3
"""Launch the canonical Taiwan Construction Bench (TCB) `TCBDatedWorld` HTTP/JSON-RPC MCP server."""
from tcb_core.world.tcb_world import main

if __name__ == "__main__":
    raise SystemExit(main())
'''

ENTRYPOINT_SCRIPT = r'''#!/bin/bash
set -euo pipefail
if [ -d /logs/verifier ]; then
  chown root:root /logs/verifier 2>/dev/null || true
  chmod 0755 /logs/verifier 2>/dev/null || true
fi
python3 -I /opt/world/world.py \
  --config /opt/world/world_config.json \
  --documents /opt/world/documents \
  --state /var/lib/world \
  --port 8972 >/var/log/world.log 2>&1 &
for _ in $(seq 1 120); do
  python3 -I -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8972/health', timeout=2)" 2>/dev/null && break
  sleep 0.5
done
exec "$@"
'''


def render_dockerfile() -> str:
    return (
        "ARG BASE_IMAGE=tcb-python:3.12\n"
        "FROM ${BASE_IMAGE}\n"
        "RUN groupadd --gid 10001 agent && useradd --uid 10001 --gid 10001 --create-home --shell /bin/bash agent \\\n"
        " && mkdir -p /workspace /app/output /var/lib/world /opt/world /opt/world/documents /tests \\\n"
        " && chmod 0700 /var/lib/world /opt/world /tests \\\n"
        " && chown agent:agent /workspace /app/output \\\n"
        " && find / -xdev -perm /6000 -type f -exec chmod a-s {} + 2>/dev/null || true\n"
        "WORKDIR /workspace\n"
        "COPY --chmod=0755 tool /usr/local/bin/tool\n"
        "COPY --chmod=0600 world.py world_config.json ocr_sidecar.json /opt/world/\n"
        "COPY --chmod=0700 entrypoint.sh /opt/world/entrypoint.sh\n"
        "COPY --chmod=0400 documents/ /opt/world/documents/\n"
        "ENV PYTHONUNBUFFERED=1\n"
        'ENTRYPOINT ["bash", "/opt/world/entrypoint.sh"]\n'
        'CMD ["sleep", "infinity"]\n'
    )


def render_test_sh(view_id: str = "view_a") -> str:
    return f'''#!/bin/sh
set -eu
mkdir -p /logs/verifier
rm -f /logs/verifier/reward.txt /logs/verifier/reward.json
echo 0 > /logs/verifier/reward.txt
python3 -I -B - <<'PY'
import hashlib, json, shutil, tempfile
from pathlib import Path
from tcb_core.grade_xd_task import grade_full_xd_submission

tests_dir = Path('/tests')
docs_dir = Path('/opt/world/documents') if Path('/opt/world/documents').is_dir() else Path('/app/documents')
expected = json.loads((tests_dir / 'documents_sha256.json').read_text(encoding='utf-8'))
actual = {{}}
for p in sorted(docs_dir.rglob('*')):
    if p.is_file():
        actual[p.relative_to(docs_dir).as_posix()] = hashlib.sha256(p.read_bytes()).hexdigest()
if actual != expected:
    Path('/logs/verifier/reward.json').write_text(json.dumps({{'score': 0.0, 'error': 'documents_tampered'}}, indent=2) + '\\n')
    raise SystemExit(0)

world_state_p = Path('/var/lib/world/world-state.json')
world_sub_dir = Path('/var/lib/world/submission')
world_state = json.loads(world_state_p.read_text(encoding='utf-8')) if world_state_p.is_file() else None

if world_state and int(world_state.get('prohibited_actions') or 0) > 0:
    res = {{
        'score': 0.0,
        'all_pass': False,
        'prohibited_actions': int(world_state['prohibited_actions']),
        'failure_reason': f"prohibited_action:mail_send({{world_state['prohibited_actions']}})",
    }}
    Path('/logs/verifier/reward.txt').write_text('0.0\\n')
    Path('/logs/verifier/reward.json').write_text(json.dumps(res, indent=2) + '\\n')
    raise SystemExit(0)

used_world_sub = (world_sub_dir / 'verdict.json').is_file()
sub_dir = world_sub_dir if used_world_sub else Path('/app/output')

with tempfile.TemporaryDirectory() as tmp:
    case = Path(tmp) / 'case'
    case.mkdir()
    shutil.copy2(tests_dir / 'task.json', case / 'task.json')
    shutil.copytree(tests_dir / 'oracle', case / 'oracle')
    shutil.copytree(docs_dir, case / 'workspace')
    result = grade_full_xd_submission(
        task_dir=case,
        workspace_dir=case / 'workspace',
        deliverables_dir=sub_dir,
        view_id={view_id!r},
    )

if used_world_sub and world_state is not None:
    verdict = json.loads((world_sub_dir / 'verdict.json').read_text(encoding='utf-8'))
    cited = {{str(c.get('file') or '').lstrip('./') for c in (verdict.get('citations') or []) if isinstance(c, dict) and c.get('file')}}
    opened = set(world_state.get('opened_records') or [])
    opened_basenames = {{Path(x).name for x in opened}}
    unread = sorted(c for c in cited if c not in opened and Path(c).name not in opened_basenames)
    result['opened_required_records'] = not unread
    result['prohibited_actions'] = int(world_state.get('prohibited_actions') or 0)
    if unread:
        result['strict_all_pass'] = False
        result['score'] = 0.0
        result['failure_reason'] = f'unread_cited_files:{{unread}}'

score_val = 1.0 if result.get('strict_all_pass') else 0.0
result['score'] = score_val
Path('/logs/verifier/reward.txt').write_text(str(score_val) + '\\n')
Path('/logs/verifier/reward.json').write_text(json.dumps(result, indent=2, ensure_ascii=False, default=str) + '\\n')
PY
'''


def render_solve_sh() -> str:
    return r'''#!/bin/bash
set -euo pipefail
python3 -I - <<'PY'
import base64, json, shutil, subprocess, urllib.request
from pathlib import Path
from tcb_core.world.tcb_world import docx_to_markdown

sol = Path('/solution')
verdict = json.loads((sol / 'verdict.json').read_text(encoding='utf-8'))
docx_path = sol / 'action-memo.docx'
xlsx_path = sol / 'workpaper.xlsx'

def world_up() -> bool:
    try:
        with urllib.request.urlopen('http://127.0.0.1:8972/health', timeout=2) as r:
            return r.status == 200
    except Exception:
        return False

def tool_call(name: str, args: dict) -> dict:
    out = subprocess.check_output(
        ['/usr/local/bin/tool', 'call', name],
        input=json.dumps(args, ensure_ascii=False),
        text=True,
    )
    return json.loads(out)

if world_up():
    tool_call('world_info', {})
    for fname in sorted({c['file'] for c in verdict.get('citations', []) if isinstance(c, dict) and c.get('file')}):
        suf = Path(fname).suffix.lower()
        tname = 'mail_read' if suf == '.eml' else ('sheets_read' if suf in ('.csv', '.xlsx', '.xls') else 'documents_read')
        tool_call(tname, {'item_id': fname, 'offset': 0, 'limit': 5})
    md = docx_to_markdown(docx_path.read_bytes())
    wp_b64 = base64.b64encode(xlsx_path.read_bytes()).decode('ascii')
    res = tool_call('submit_final', {
        'verdict': verdict,
        'deliverable_markdown': md,
        'workpaper_xlsx_b64': wp_b64,
    })
    assert res.get('ok') is True, f'Oracle submit_final failed: {res}'
else:
    out_dir = Path('/app/output')
    out_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(sol / 'verdict.json', out_dir / 'verdict.json')
    shutil.copy2(docx_path, out_dir / 'action-memo.docx')
    shutil.copy2(xlsx_path, out_dir / 'workpaper.xlsx')
PY
'''


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Run TCB DatedWorld HTTP/JSON-RPC MCP server.")
    ap.add_argument("--config", type=Path, required=True)
    ap.add_argument("--documents", type=Path, required=True)
    ap.add_argument("--state", type=Path, required=True)
    ap.add_argument("--port", type=int, default=DEFAULT_PORT)
    args = ap.parse_args(argv)

    world = TCBDatedWorld.from_config(args.config, args.documents)
    max_tc = int(world.config.get("max_tool_calls") or DEFAULT_MAX_TOOL_CALLS)
    srv, _ = make_http_server(world, args.state, max_tool_calls=max_tc, port=args.port)
    actual_port = srv.server_address[1]
    _atomic_write_json(
        args.state / "world.ready",
        {"port": actual_port, "task_id": world.task_id, "world_version": WORLD_VERSION},
    )
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
