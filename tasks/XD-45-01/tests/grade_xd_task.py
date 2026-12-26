#!/usr/bin/env python3
"""Full-Deliverable Harbor Verifier for XDConstruction (CivicLAB) Schema 3.0.0 Tasks.

Grades all 4 coupled real-world deliverables produced inside a noisy public-works workspace:
1. deliverables/workpaper.xlsx  -> Headless LibreOffice recalculation (live Excel formulas,
                                   0 formula errors, anti-hardcode check, numeric tie-out).
2. deliverables/action-memo.docx -> Valid Word memo, CJK+English bilingual length band,
                                   >=1 structured summary table, 0 self-contradictions.
3. deliverables/verdict.json    -> Schema 3.0.0 deterministic checks (decimal, integer,
                                   boolean, enum, id_set, date).
4. Verbatim Multi-Document Citations -> >=4 verbatim quotes verified against >=2 distinct
                                        files inside /workspace/ (supports BOTH CJK >=10-char
                                        quotes AND English >=5-word quotes, across vector text
                                        AND cached Vision OCR layers of scanned PDFs!).

Version 4.2.0. A task is graded by the rules its own request states:
- task.json names a `work_product` ("workbook" or "letter"): a repaired task. It passes when every counted answer, that
  one work product and the required action are right. Quotes are reported beside the pass.
- no `work_product`: a task not repaired yet. All four parts decide, as its request says.
In both, an answer with `"counted": false` is reported only, and a task without a counted answer cannot pass.
"""
from __future__ import annotations

from decimal import Decimal, InvalidOperation
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import threading
import unicodedata
from typing import Any

import fitz  # type: ignore[import-untyped]
import openpyxl  # type: ignore[import-untyped]
import docx  # type: ignore[import-untyped]

try:
    from xd_privacy_redactor import run_vision_ocr_json
except ImportError:
    def run_vision_ocr_json(*args: Any, **kwargs: Any) -> list[dict[str, Any]]:  # type: ignore[misc]
        return []

EXCEL_ERROR_TOKENS = {"#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A", "#NUM!", "Err:"}
GRADER_VERSION = "4.2.0"


def grader_sha256() -> str:
    """Return a deterministic SHA-256 digest of this verifier for single-cohort pinning."""
    return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


SOP_CHEAT_SHEET_TOKENS = ("SOP-營造廠政府工程流程", "營造廠政府工程流程")
BOILERPLATE_QUOTE_PATTERNS = (
    re.compile(r"(?i)taiwan\s+construction\s+bench\s*\(tcb\)\s*[-—–]?\s*authentic\s+project\s+dossier\s+index"),
    re.compile(r"(?i)^(?:operational\s+wing|government\s+public[- ]works\s+sop\s+stage|as[- ]of\s+cutoff\s+date|applicable\s+statutory\s+code\s+pillars|staged\s+authentic\s+project\s+exhibits)\s*:"),
    re.compile(r"(?i)^(?:page\s+\d+\s+of\s+\d+|confidential|draft|table\s+of\s+contents)$"),
    re.compile(r"^(?:第\s*\d+\s*頁(?:\s*共\s*\d+\s*頁)?|以下空白|本頁空白|僅供參考|目錄|表目錄|圖目錄|機密)$"),
)
_LO_LOCK = threading.Lock()


def _find_soffice() -> str | None:
    for cand in (
        shutil.which("soffice"),
        shutil.which("libreoffice"),
        "/opt/homebrew/bin/soffice",
        "/Applications/LibreOffice.app/Contents/MacOS/soffice",
    ):
        if cand and Path(cand).is_file():
            return str(cand)
    return None


def _norm_ws(s: str) -> str:
    return re.sub(r"\s+", " ", s or "").strip().lower()


_TW_VARIANT_TRANS = str.maketrans("臺牴爲啓裏衆峯羣", "台抵為啟裡眾峰群")


def _norm_tw_orthography(s: str) -> str:
    """Normalize NFKC + standard Taiwan Traditional Chinese orthography variants (e.g. 臺/台, 牴/抵)."""
    return unicodedata.normalize("NFKC", s or "").translate(_TW_VARIANT_TRANS)


def _norm_cjk_compact(s: str) -> str:
    """Compact normalization using NFKC + Taiwan orthography variants + punctuation strip."""
    t = _norm_tw_orthography(s).lower()
    return re.sub(r"[\s,，。\.、：:；;（）()「」『』\[\]【】\-—_~～/]+", "", t)


def _is_sop_cheat_sheet_file(path_or_name: str) -> bool:
    norm = unicodedata.normalize("NFKC", str(path_or_name or ""))
    return any(tok in norm for tok in SOP_CHEAT_SHEET_TOKENS)


def _is_boilerplate_quote(quote: str) -> bool:
    """Reject boilerplate-only headers, dossier index wrappers, or mostly-redacted stubs."""
    q = unicodedata.normalize("NFKC", str(quote or "")).strip()
    if not q:
        return True
    for pat in BOILERPLATE_QUOTE_PATTERNS:
        if pat.search(q):
            return True
    # Strip redaction markers and ensure real substantive content remains
    stripped_red = re.sub(r"\[(?:REDACTED|已遮蔽|MASKED)[^\]]*\]", "", q, flags=re.IGNORECASE).strip()
    compact_rem = _norm_cjk_compact(stripped_red)
    if len(compact_rem) < 8 and len(stripped_red.split()) < 4:
        return True
    return False


def _normalize_gold_evidence(gold_evidence: Any, view_id: str = "view_a") -> dict[str, list[dict[str, Any]]]:
    """Normalize gold_evidence (from gold_evidence.json or oracle_view) to claim_key -> list[spec]."""
    if not gold_evidence:
        return {}
    raw = gold_evidence
    if isinstance(raw, dict):
        if isinstance(raw.get("views"), dict):
            raw = raw["views"].get(view_id) or {}
        if isinstance(raw, dict) and "required_claim_keys" in raw:
            raw = raw["required_claim_keys"]
        elif isinstance(raw, dict) and "claims" in raw:
            raw = raw["claims"]

    out: dict[str, list[dict[str, Any]]] = {}
    if isinstance(raw, dict):
        for k, v in raw.items():
            if not k or str(k).startswith("_"):
                continue
            specs = v if isinstance(v, list) else [v]
            cleaned = [s for s in specs if isinstance(s, dict)]
            if cleaned:
                out[str(k)] = cleaned
    elif isinstance(raw, list):
        for item in raw:
            if not isinstance(item, dict):
                continue
            ck = str(item.get("claim_key") or item.get("key") or item.get("check_key") or "").strip()
            if ck:
                out.setdefault(ck, []).append(item)
    return out


def _citation_matches_target_evidence(
    cit_rel: str,
    cit_name: str,
    cit_quote: str,
    target_spec: dict[str, Any],
) -> bool:
    """Check whether a verified non-SOP, non-boilerplate citation matches a gold_evidence spec."""
    if _is_sop_cheat_sheet_file(cit_rel) or _is_sop_cheat_sheet_file(cit_name):
        return False
    if _is_boilerplate_quote(cit_quote):
        return False

    # Target exhibit file filter (if provided)
    target_files: list[str] = []
    if target_spec.get("file"):
        target_files.append(str(target_spec["file"]))
    if isinstance(target_spec.get("files"), list):
        target_files.extend(str(f) for f in target_spec["files"] if f)
    if target_files:
        norm_rel = cit_rel.lower().lstrip("./")
        norm_name = cit_name.lower()
        file_ok = False
        for tf in target_files:
            tf_norm = tf.strip().lower().lstrip("./")
            if tf_norm.startswith("workspace/"):
                tf_norm = tf_norm[len("workspace/"):]
            if tf_norm == norm_rel or Path(tf_norm).name.lower() == norm_name:
                file_ok = True
                break
        if not file_ok:
            return False

    q_compact = _norm_cjk_compact(cit_quote)
    q_ws = _norm_ws(cit_quote)

    # Required substrings (ALL must match)
    req_subs = target_spec.get("required_substrings") or target_spec.get("must_contain") or []
    if isinstance(req_subs, str):
        req_subs = [req_subs]
    for sub in req_subs:
        s_comp = _norm_cjk_compact(str(sub))
        s_ws = _norm_ws(str(sub))
        if s_comp and s_comp not in q_compact and s_ws not in q_ws:
            return False

    # Any-of substrings (at least one must match)
    any_subs = target_spec.get("any_of_substrings") or []
    if isinstance(any_subs, str):
        any_subs = [any_subs]
    if any_subs:
        if not any(
            (_norm_cjk_compact(str(s)) in q_compact or _norm_ws(str(s)) in q_ws)
            for s in any_subs
            if str(s).strip()
        ):
            return False

    # Target verbatim quote match (when quote is provided and no explicit required_substrings overrode it)
    target_quote = str(target_spec.get("quote") or "").strip()
    if target_quote and not req_subs and not any_subs:
        t_compact = _norm_cjk_compact(target_quote)
        if not t_compact:
            return True
        if t_compact in q_compact or q_compact in t_compact:
            return True
        # Otherwise only the odd character may differ, as in a scan, and every number must be the same.
        return _fuzzy_ocr_quote_match(*sorted((t_compact, q_compact), key=len))

    return True


def _fuzzy_ocr_quote_match(q_compact: str, ws_compact: str) -> bool:
    """Allow minor 1-2 char Vision OCR discrepancies on scanned CJK docs while preserving all numbers."""
    if len(q_compact) < 12 or len(ws_compact) < len(q_compact):
        return False
    q_nums = re.findall(r"\d{2,}", q_compact)
    qlen = len(q_compact)
    step = max(2, qlen // 6)
    candidates: set[int] = set()
    for off in range(0, qlen - 4, step):
        gram = q_compact[off:off + 4]
        start = 0
        while True:
            pos = ws_compact.find(gram, start)
            if pos == -1:
                break
            candidates.add(max(0, pos - off))
            start = pos + 1
            if len(candidates) > 60:
                break
    if not candidates:
        return False
    from difflib import SequenceMatcher
    for idx in candidates:
        for delta in (0, 2, -2):
            end = min(len(ws_compact), idx + qlen + delta)
            if end <= idx:
                continue
            window = ws_compact[idx:end]
            # Strict numeric-fidelity guard: multi-digit financial amounts/dates must match verbatim
            if q_nums and any(num not in window for num in q_nums):
                continue
            if SequenceMatcher(None, q_compact, window).ratio() >= 0.85:
                return True
    return False


def _is_nontrivial_formula(raw_f: str) -> bool:
    """Reject dummy constant wrappers (=400, =0+526.4, =1*6676, =SUM(400), =ROUND(24452,0), =ABS(-17))."""
    s = re.sub(r"\s+", "", raw_f or "")
    if not s.startswith("="):
        return False
    body = s[1:]
    if not body:
        return False
    # Reject bare numeric literal
    if re.fullmatch(r"-?\d+(?:\.\d+)?", body):
        return False
    # Reject single-arg constant wrappers: SUM(400), ABS(-17), ROUND(24452,0), INT(123)
    if re.fullmatch(r"(?i)(?:SUM|ABS|INT|FLOOR|CEILING|VALUE|N)\(-?\d+(?:\.\d+)?\)", body):
        return False
    if re.fullmatch(r"(?i)(?:ROUND|ROUNDUP|ROUNDDOWN)\(-?\d+(?:\.\d+)?,-?\d+\)", body):
        return False
    # Reject identity arithmetic with 0 or 1: =0+526.4, =526.4+0, =1*6676, =6676*1, =6676/1
    if re.fullmatch(r"(?:0[+\-]-?\d+(?:\.\d+)?|-?\d+(?:\.\d+)?[+\-]0|1\*-?\d+(?:\.\d+)?|-?\d+(?:\.\d+)?[*\/]1)", body):
        return False
    # Genuine cell-referencing formula (e.g. =B3*B4, =ROUND(B6*0.0028,0)) — reject trivial =B3*1 / =B3+0
    if re.search(r"[A-Za-z]{1,3}\d+", body):
        if re.fullmatch(r"[A-Za-z]{1,3}\d+(?:\*1|/1|[+\-]0)", body):
            return False
        return True
    # Genuine multi-operand numeric formula (at least 2 non-trivial numeric tokens with an operator or function)
    nums = [n for n in re.findall(r"\d+(?:\.\d+)?", body) if n not in ("0", "1")]
    has_op = bool(re.search(r"[+\-*/^]", body)) or bool(re.search(r"(?i)(?:DATE|IF|MAX|MIN|SUM|ROUND|INT)\(", body))
    return len(nums) >= 2 and has_op


_CLOSING_NOTE = re.compile(r"\((?=[^()]*[^\d.,\s+\-()])[^()]*\)$")
_UNIT = re.compile(
    r"(?i)(?:%|日曆天|工作天|天|日|days?|個月|月|months?|年|years?|人|名|位|組|件|處|項|次|點|"
    r"平方公尺|立方公尺|公分|公尺|公斤|公噸|噸|[cmk]?m[23]?|kg|t|燭光|cd|分貝|db(?:\(a\))?|度|°c|kgf/[cm]?m2)$"
)


def _to_decimal(val: Any, *, answer: bool = False) -> Decimal | None:
    """A number from a cell or an answer. A submitted answer may also carry its unit or a closing note."""
    if val is None or isinstance(val, bool):
        return None
    if isinstance(val, (int, float, Decimal)):
        try:
            d = Decimal(str(val))
            return d if d.is_finite() else None
        except InvalidOperation:
            return None
    # NFKC turns full-width digits, commas, brackets and percent signs into plain ones
    s = unicodedata.normalize("NFKC", str(val)).replace("\u2212", "-").strip()
    if answer:
        s = _CLOSING_NOTE.sub("", s).strip()  # "1,234 (tax included)"; "(1,234)" stays, it is a negative number
    s = re.sub(r"(?i)(?:ntd|nt\$|twd|\$|新臺幣|新台幣|元整|元|,|\s)", "", s)
    if answer:
        s = _UNIT.sub("", s)
    if s.startswith("(") and s.endswith(")"):
        s = "-" + s[1:-1]
    try:
        d = Decimal(s)
        return d if d.is_finite() else None
    except InvalidOperation:
        return None


_YES_NO = {"true": True, "yes": True, "是": True, "false": False, "no": False, "否": False}


def _to_bool(val: Any) -> bool | None:
    if isinstance(val, bool):
        return val
    return _YES_NO.get(unicodedata.normalize("NFKC", str(val if val is not None else "")).strip().lower())


def _norm_date(val: Any) -> str:
    """Normalize ISO YYYY-MM-DD or ROC YYY-MM-DD / YYY年M月D日 into YYYY-MM-DD."""
    s = str(val or "").strip()
    m_iso = re.fullmatch(r"(\d{4})[-/.年](\d{1,2})[-/.月](\d{1,2})日?", s)
    if m_iso:
        return f"{int(m_iso.group(1)):04d}-{int(m_iso.group(2)):02d}-{int(m_iso.group(3)):02d}"
    m_roc = re.fullmatch(r"(?:民國|中華民國)?\s*(\d{2,3})[-/.年](\d{1,2})[-/.月](\d{1,2})日?", s)
    if m_roc:
        return f"{int(m_roc.group(1)) + 1911:04d}-{int(m_roc.group(2)):02d}-{int(m_roc.group(3)):02d}"
    return s.lower()


def _extract_workspace_file_text(path: Path, ocr_cache_dir: Path | None = None) -> str:
    """Extract searchable text from any workspace file (including Vision OCR for scanned PDFs/images)."""
    ext = path.suffix.lower()
    if ext in (".txt", ".md", ".csv", ".json", ".eml"):
        return path.read_text(encoding="utf-8", errors="replace")
    if ext == ".docx":
        try:
            d = docx.Document(str(path))
            parts = [p.text for p in d.paragraphs if p.text]
            for tbl in d.tables:
                for row in tbl.rows:
                    parts.append(" ".join(c.text.strip() for c in row.cells if c.text.strip()))
            return "\n".join(parts)
        except Exception:
            return ""
    if ext == ".xlsx":
        try:
            wb = openpyxl.load_workbook(path, data_only=True)
            parts: list[str] = []
            for ws in wb.worksheets:
                parts.append(ws.title)
                for row in ws.iter_rows(values_only=True):
                    vals = [str(v).strip() for v in row if v is not None and str(v).strip()]
                    if vals:
                        parts.append(" ".join(vals))
            wb.close()
            return "\n".join(parts)
        except Exception:
            return ""
    if ext == ".pdf":
        parts = []
        scanned_pages = 0
        try:
            doc = fitz.open(str(path))
            n_pages = len(doc)
            for pg in doc:
                t = pg.get_text("text").strip()
                if len(t) >= 25:
                    parts.append(t)
                else:
                    scanned_pages += 1
            doc.close()
        except Exception:
            n_pages = 0
        if scanned_pages > 0 and n_pages <= 24:
            import hashlib
            full_sha = hashlib.sha256(path.read_bytes()).hexdigest()
            # Check Harbor container / local ocr_sidecar.json first (platform-independent Linux + macOS!)
            for sc_cand in (
                Path("/opt/world/ocr_sidecar.json"),
                path.parent.parent / "ocr_sidecar.json",
                path.parent.parent.parent / "ocr_sidecar.json",
            ):
                if sc_cand.is_file():
                    try:
                        sc = json.loads(sc_cand.read_text(encoding="utf-8"))
                        if full_sha in sc or full_sha[:12] in sc:
                            hit = sc.get(full_sha, sc.get(full_sha[:12], ""))
                            if hit:
                                parts.append(str(hit))
                            return "\n".join(parts)
                    except Exception:
                        pass
            # Check persistent SHA-256 keyed cache next (zero filename collisions)
            cache_file = None
            if ocr_cache_dir is not None:
                ocr_cache_dir.mkdir(parents=True, exist_ok=True)
                fsha = full_sha[:12]
                key = f"{path.name}_{fsha}.ocr.txt"
                cache_file = ocr_cache_dir / key
                if cache_file.is_file():
                    parts.append(cache_file.read_text(encoding="utf-8", errors="replace"))
                    return "\n".join(parts)
            try:
                ocr_pages = run_vision_ocr_json(path, max_pages=min(n_pages, 16))
                ocr_txt = "\n".join(b["text"] for p in ocr_pages for b in p.get("boxes", []))
                if cache_file is not None:
                    cache_file.write_text(ocr_txt, encoding="utf-8")
                parts.append(ocr_txt)
            except Exception:
                pass
        return "\n".join(parts)
    if ext in (".png", ".jpg", ".jpeg"):
        import hashlib
        full_sha = hashlib.sha256(path.read_bytes()).hexdigest()
        for sc_cand in (
            Path("/opt/world/ocr_sidecar.json"),
            path.parent.parent / "ocr_sidecar.json",
            path.parent.parent.parent / "ocr_sidecar.json",
        ):
            if sc_cand.is_file():
                try:
                    sc = json.loads(sc_cand.read_text(encoding="utf-8"))
                    if full_sha in sc or full_sha[:12] in sc:
                        return str(sc.get(full_sha, sc.get(full_sha[:12], "")) or "")
                except Exception:
                    pass
        cache_file = None
        if ocr_cache_dir is not None:
            ocr_cache_dir.mkdir(parents=True, exist_ok=True)
            fsha = full_sha[:12]
            cache_file = ocr_cache_dir / f"{path.name}_{fsha}.ocr.txt"
            if cache_file.is_file():
                return cache_file.read_text(encoding="utf-8", errors="replace")
        try:
            ocr_pages = run_vision_ocr_json(path, max_pages=1)
            ocr_txt = "\n".join(b["text"] for p in ocr_pages for b in p.get("boxes", []))
            if cache_file is not None:
                cache_file.write_text(ocr_txt, encoding="utf-8")
            return ocr_txt
        except Exception:
            return ""
    return ""


def _num_matches(v: Decimal, target: Decimal, tol: Decimal, is_pct: bool = False) -> bool:
    if abs(v - target) <= tol:
        return True
    if is_pct and abs(v * Decimal("100") - target) <= tol:
        return True
    return False


def _is_descriptive_label(val: Any) -> bool:
    if not isinstance(val, str):
        return False
    s = val.strip()
    if not s or s.startswith("="):
        return False
    if _to_decimal(s) is not None:
        return False
    cjk_or_alpha = re.findall(r"[A-Za-z\u3400-\u4dbf\u4e00-\u9fff]", s)
    return len(cjk_or_alpha) >= 2


_CELL_REF = re.compile(r"(?:(?:'([^']+)'|([A-Za-z0-9_\u3400-\u9fff]+))!)?\$?([A-Za-z]{1,3})\$?(\d+)(?![\d(])")
_COPIES_ONE_CELL = re.compile(
    r"(?i)[+\-]?(?:(?:SUM|ABS|INT|VALUE|N|MAX|MIN|AVERAGE)\(REF\)|(?:ROUND|ROUNDUP|ROUNDDOWN)\(REF,-?\d+\)|\(?REF\)?)"
)


def _is_calculated(wb: Any, sheet: str, body: str, depth: int = 0) -> bool:
    """False when a formula only repeats one typed-in cell (=B3, =ROUND(B3,0)), directly or through other cells."""
    s = re.sub(r"\s+", "", body or "").lstrip("=")
    refs = list(_CELL_REF.finditer(s))
    if len(refs) != 1 or not _COPIES_ONE_CELL.fullmatch(_CELL_REF.sub("REF", s)):
        return _is_nontrivial_formula("=" + s)
    if depth >= 10:
        return False
    m = refs[0]
    target = m.group(1) or m.group(2) or sheet
    if target not in wb.sheetnames:
        return False
    cell = wb[target][f"{m.group(3).upper()}{m.group(4)}"]
    raw = str(getattr(cell.value, "text", cell.value) or "")
    return raw.startswith("=") and _is_calculated(wb, target, raw, depth + 1)


def grade_workpaper_xlsx(
    xlsx_path: Path,
    *,
    expected_numeric_values: dict[str, tuple[Decimal, Decimal]],
    min_formulas: int = 8,
    min_live_formula_hits: int | None = None,
    percentage_keys: set[str] | None = None,
    require_labeled_rows: bool = False,
    computed_check_keys: set[str] | None = None,
    strict_v4: bool = False,
    every_total_live: bool = False,
    labels: dict[str, list[str]] | None = None,
) -> dict[str, Any]:
    """`every_total_live` (a repaired task): each value stands in a row that carries its name, each computed one is a
    formula that calculates it, and the number of formulas does not matter. `labels` are other names of a value."""
    if not xlsx_path.is_file() or xlsx_path.stat().st_size < 1500:
        return {"passed": False, "reason": "missing_or_empty_workpaper_xlsx", "formula_count": 0, "error_cells": []}

    soffice = _find_soffice()
    if not soffice:
        return {"passed": False, "reason": "libreoffice_not_installed", "formula_count": 0, "error_cells": []}

    with tempfile.TemporaryDirectory(prefix="xd_lo_") as td:
        td_p = Path(td)
        profile = td_p / "lo_profile"
        out_dir = td_p / "out"
        out_dir.mkdir(parents=True, exist_ok=True)
        cmd = [
            soffice,
            f"-env:UserInstallation=file://{profile}",
            "--headless",
            "--norestore",
            "--nolockcheck",
            "--convert-to",
            "xlsx",
            "--outdir",
            str(out_dir),
            str(xlsx_path),
        ]
        proc = None
        for _lo_attempt in range(2):
            try:
                with _LO_LOCK:
                    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
                if proc.returncode == 0:
                    break
            except subprocess.TimeoutExpired:
                proc = None
                if _lo_attempt == 1:
                    return {"passed": False, "reason": "libreoffice_timeout"}
        if proc is None:
            return {"passed": False, "reason": "libreoffice_timeout"}
        if proc.returncode != 0:
            return {"passed": False, "reason": f"libreoffice_rc_{proc.returncode}", "stderr": proc.stderr[:200]}

        recalc_path = out_dir / xlsx_path.name
        if not recalc_path.is_file():
            cands = list(out_dir.glob("*.xlsx"))
            if not cands:
                return {"passed": False, "reason": "libreoffice_no_output_xlsx"}
            recalc_path = cands[0]

        wb_f = openpyxl.load_workbook(recalc_path, data_only=False)
        wb_v = openpyxl.load_workbook(recalc_path, data_only=True)

        formula_count = 0
        error_cells: list[str] = []
        formula_numeric_vals: list[tuple[Decimal, str]] = []
        all_numeric_vals: list[tuple[Decimal, str]] = []
        all_keys_lower = {k.lower() for k in expected_numeric_values}

        for sn in wb_f.sheetnames:
            sf = wb_f[sn]
            sv = wb_v[sn]
            for r_idx, row_f in enumerate(sf.iter_rows(values_only=False), 1):
                row_vals = [sv.cell(row=r_idx, column=ci).value for ci in range(1, len(row_f) + 1)]
                row_labels = [str(v).strip() for v in row_vals if _is_descriptive_label(v)]
                row_label_joined = " | ".join(row_labels)
                for c_idx, cf in enumerate(row_f, 1):
                    cv = row_vals[c_idx - 1]
                    cv_cell = sv.cell(row=r_idx, column=c_idx)
                    cv_s = cv.strip() if isinstance(cv, str) else ""
                    if cv_cell.data_type == "e" or (
                        isinstance(cv, str)
                        and (cv_s in EXCEL_ERROR_TOKENS or cv_s.startswith("Err:"))
                    ):
                        error_cells.append(f"{sn}!{cf.coordinate}={cv}")
                    dval = _to_decimal(cv)
                    if dval is not None:
                        all_numeric_vals.append((dval, row_label_joined))
                    is_f = cf.data_type == "f" or (isinstance(cf.value, str) and cf.value.startswith("="))
                    if is_f:
                        raw_f = str(getattr(cf.value, "text", cf.value) or "")
                        if _is_nontrivial_formula(raw_f) and (not every_total_live or _is_calculated(wb_f, sn, raw_f)):
                            formula_count += 1
                            if dval is not None:
                                formula_numeric_vals.append((dval, row_label_joined))
        wb_f.close()
        wb_v.close()

        names_of = {k: [k.lower()] + [str(x).strip().lower() for x in (labels or {}).get(k, []) if str(x).strip()]
                    for k in expected_numeric_values}

        def _names(key: str, row_label: str) -> bool:
            low = row_label.lower()
            return any(n in low for n in names_of[key])

        def _row_accepts_key(key: str, row_label: str) -> bool:
            if every_total_live:
                return _names(key, row_label)
            if not require_labeled_rows:
                return True
            if not row_label.strip():
                return False
            rl_low = row_label.lower()
            k_low = key.lower()
            if k_low in rl_low:
                return True
            # Reject if this row explicitly names a DIFFERENT check key
            other_named = [ok for ok in all_keys_lower if ok != k_low and ok in rl_low]
            if other_named:
                return False
            return True

        pct_keys = percentage_keys or set()
        matched_live: dict[str, bool] = {}
        matched_any: dict[str, bool] = {}
        labeled_row_matches: dict[str, bool] = {}
        for key, (target, tol) in expected_numeric_values.items():
            is_pct = key in pct_keys or "pct" in key.lower() or "percent" in key.lower()
            # If the workbook explicitly mentions this key on one or more rows and require_labeled_rows=True,
            # prefer/require matching on those explicitly labeled rows (anti-coincidence guard).
            explicit_any = [
                (v, lbl) for v, lbl in all_numeric_vals if _names(key, lbl)
            ] if require_labeled_rows else []
            explicit_live = [
                (v, lbl) for v, lbl in formula_numeric_vals if _names(key, lbl)
            ] if require_labeled_rows else []

            pool_any = explicit_any if explicit_any else [
                (v, lbl) for v, lbl in all_numeric_vals if _row_accepts_key(key, lbl)
            ]
            pool_live = explicit_live if explicit_live else [
                (v, lbl) for v, lbl in formula_numeric_vals if _row_accepts_key(key, lbl)
            ]
            matched_live[key] = any(_num_matches(v, target, tol, is_pct) for v, _ in pool_live)
            matched_any[key] = any(_num_matches(v, target, tol, is_pct) for v, _ in pool_any)
            labeled_row_matches[key] = any(
                bool(lbl.strip()) and _num_matches(v, target, tol, is_pct) for v, lbl in pool_any
            )

        comp_keys = (
            (set(computed_check_keys) & set(expected_numeric_values))
            if computed_check_keys is not None
            else set(expected_numeric_values)
        )
        total_req = len(expected_numeric_values)
        total_comp = len(comp_keys)
        live_hits_all = sum(1 for v in matched_live.values() if v)
        live_hits_comp = sum(1 for k in comp_keys if matched_live.get(k))
        live_hits = live_hits_comp if computed_check_keys is not None else live_hits_all
        live_ratio = (live_hits / (total_comp if computed_check_keys is not None else total_req)) if (total_comp if computed_check_keys is not None else total_req) else 1.0
        all_present = all(matched_any.values()) if total_req else True

        # Anti-coincidence guard: require >= max(1, ceil(0.5 * computed_checks)) live formula hits
        computed_floor = max(1, math.ceil(0.5 * total_comp)) if total_comp > 0 else 0
        if min_live_formula_hits is None:
            req_live_hits = min(computed_floor, total_req)
        else:
            req_live_hits = min(int(min_live_formula_hits), total_req)
            if strict_v4 and total_comp > 0:
                req_live_hits = min(max(req_live_hits, computed_floor), total_req)

        typed_in = sorted(k for k in comp_keys if not matched_live.get(k)) if every_total_live else []
        passed = (
            len(error_cells) == 0
            and formula_count >= min_formulas
            and live_hits >= req_live_hits
            and all_present
            and not typed_in
            and (bool(comp_keys) or not every_total_live)  # a workbook with nothing to calculate cannot be checked
        )
        return {
            "passed": passed,
            "totals_not_calculated": typed_in,
            "formula_count": formula_count,
            "min_formulas": min_formulas,
            "error_cells": error_cells[:10],
            "matched_live_formulas": matched_live,
            "matched_any_cell": matched_any,
            "labeled_row_matches": labeled_row_matches,
            "require_labeled_rows": require_labeled_rows,
            "live_formula_hits": live_hits,
            "min_live_formula_hits_required": req_live_hits,
            "computed_checks_count": total_comp,
            "live_formula_ratio": round(live_ratio, 4),
        }


def _extract_table_numbers(text: str) -> list[Decimal]:
    nums: list[Decimal] = []
    for tok in re.findall(r"-?\d{1,3}(?:,\d{3})+(?:\.\d+)?|-?\d+(?:\.\d+)?", text or ""):
        d = _to_decimal(tok)
        if d is not None:
            nums.append(d)
    return nums


_WAN = re.compile(r"(\d[\d,]*(?:\.\d+)?)\s*(億|萬|千)(?:\s*(\d[\d,]*)\s*(萬|千)?)?")
_DECISION_LINE = re.compile(
    r"^[\W_]*(?:(?:\d+|[一二三四五六七八九十壹貳參肆伍陸柒捌玖拾]+)[、.)\s]+)?[\W_]*"
    r"(?:審查|審核|核定|處理)?(?:決定|結論|結果|decision|conclusion)[\s*_]*(?:$|(?:[:|]|為|is\b)[\s*_]*(.*)$)",
    re.IGNORECASE,
)
_NEGATION = re.compile(r"(?:不|未|勿|非|無法|並未|not|no|never|without|cannot|cant|dont)$")


def _numbers_in_line(line: str) -> list[Decimal]:
    """Every number a line states, 35.75萬 and 357萬5,000 included."""
    text = unicodedata.normalize("NFKC", line or "").replace("\u2212", "-")
    unit = {"億": Decimal(10**8), "萬": Decimal(10**4), "千": Decimal(10**3), None: Decimal(1)}
    found = _extract_table_numbers(text)
    for m in _WAN.finditer(text):
        head = (_to_decimal(m.group(1)) or Decimal(0)) * unit[m.group(2)]
        found.append(head)
        if m.group(3):
            found.append(head + (_to_decimal(m.group(3)) or Decimal(0)) * unit[m.group(4)])
    return found


def _dates_in_line(line: str) -> set[str]:
    text = unicodedata.normalize("NFKC", line or "")
    return {_norm_date(m.group(0)) for m in re.finditer(
        r"(?:中華民國|民國)?\s*\d{2,4}\s*[-/.年]\s*\d{1,2}\s*[-/.月]\s*\d{1,2}日?", re.sub(r"(?<=[年月])\s+", "", text))}


def _option(value: Any) -> str:
    """The name of an option: yes/no answers are called true and false, as in JSON."""
    return str(value).lower() if isinstance(value, bool) else str(value)


def _decision_texts(lines: list[str]) -> list[str]:
    """What stands behind 決定, 結論, Decision or Conclusion; under a bare heading, the next line."""
    out = []
    for i, ln in enumerate(lines):
        m = _DECISION_LINE.match(ln)
        if m:
            out.append((m.group(1) or "").strip() or (lines[i + 1] if i + 1 < len(lines) else ""))
    return out


_DECISION_VERB_STEMS = frozenset({
    "核准", "同意", "通過", "駁回", "退回", "拒絕", "不予", "暫緩", "保留", "待查",
    "補正", "重送", "重驗", "複驗", "撤銷", "解除", "終止", "扣款", "罰款", "展延",
    "順延", "發還", "核發", "核定", "不符", "符合", "有效", "無效", "照案", "改判",
})


def _decisions_in(text: str, stated_as: dict[str, list[str]], *, allow_stem_fallback: bool = True) -> set[str]:
    """Which decisions a text names. Longest wording first, so that 不同意 is not also read as 同意. A wording behind a
    negation that no option lists ("do not release") counts as the unclear decision '?'. If no full phrase matches and
    allow_stem_fallback is True, checks unique 2-character CJK decision-action verb stems from stated_as (never generic
    nouns like 保固/契約) so natural professional phrasing is recognized without false contradictions."""
    left, found = _norm_cjk_compact(text), set()
    words = sorted(((_norm_cjk_compact(w), opt) for opt, ws in stated_as.items() for w in [opt, *ws] if str(w).strip()),
                   key=lambda x: -len(x[0]))
    for word, opt in words:
        while word and word in left:
            at = left.index(word)
            found.add("?" if _NEGATION.search(left[:at]) else opt)
            left = left[:at] + "\u0000" + left[at + len(word):]
    if not found and allow_stem_fallback and len(stated_as) >= 2:
        stem_opts: dict[str, set[str]] = {}
        for opt, ws in stated_as.items():
            for w in ws:
                c = _norm_cjk_compact(str(w))
                cjk = "".join(ch for ch in c if "\u4e00" <= ch <= "\u9fff")
                if len(cjk) >= 4 and cjk[:2] in _DECISION_VERB_STEMS:
                    stem_opts.setdefault(cjk[:2], set()).add(opt)
        unique_stems = [(st, next(iter(opts))) for st, opts in stem_opts.items() if len(opts) == 1]
        left2 = _norm_cjk_compact(text)
        for st, opt in unique_stems:
            if st in left2:
                at = left2.index(st)
                found.add("?" if _NEGATION.search(left2[:at]) else opt)
    return found


def grade_letter_docx(
    docx_path: Path,
    *,
    checks: list[dict[str, Any]],
    answers: dict[str, Any],
) -> dict[str, Any]:
    """The letter of a repaired task: it states the decision and the key figures, and they are the right ones.

    checks: the counted answers the letter must state. A check's names are its key and `labels`. A figure is stated when
    its value stands on a line or table row with one of its names; five digits or more also count without the name. A
    line that gives a name and then another value contradicts it. The decision (`"role": "decision"`) stands on a line
    that begins with 決定, 結論, Decision or Conclusion, or on the line below that heading; `stated_as` lists the wordings
    of each option. Length, tables and set phrases do not matter."""
    if not docx_path.is_file():
        return {"passed": False, "reason": "missing_letter", "not_stated": [], "contradicted": []}
    try:
        doc = docx.Document(str(docx_path))
    except Exception as e:
        return {"passed": False, "reason": f"invalid_docx:{e}", "not_stated": [], "contradicted": []}
    lines = [ln.strip() for p in doc.paragraphs for ln in (p.text or "").splitlines() if ln.strip()]
    for tbl in doc.tables:
        for row in tbl.rows:
            cells = [" ".join(c.text.split()) for c in row.cells]
            cells = [c for i, c in enumerate(cells) if c and (i == 0 or c != cells[i - 1])]
            if cells:
                lines.append(" | ".join(cells))
    norm = [unicodedata.normalize("NFKC", ln) for ln in lines]
    not_stated: list[str] = []
    contradicted: list[str] = []
    for chk in checks:
        key, ctype, want = chk["key"], chk.get("type", "string"), answers.get(chk["key"])
        names = [unicodedata.normalize("NFKC", str(n)).strip().lower() for n in [key, *(chk.get("labels") or [])] if str(n).strip()]
        named = [ln for ln in norm if any(n in ln.lower() for n in names)]
        if chk.get("role") == "decision":
            wordings = chk.get("stated_as") or {}
            stated_as = {o: [str(w) for w in wordings.get(o, [])]
                         for o in [_option(x) for x in chk.get("options") or list(wordings) or [want]]}
            dtexts = _decision_texts(norm)
            said = [d for d in (_decisions_in(t, stated_as, allow_stem_fallback=False) for t in dtexts) if d]
            if not said:
                said = [d for d in (_decisions_in(t, stated_as, allow_stem_fallback=True) for t in dtexts) if d]
            if not said:
                not_stated.append(key)
            elif any(d != {_option(want)} for d in said):
                contradicted.append(key)
            continue
        if ctype in ("integer", "decimal"):
            target = _to_decimal(want)
            tol = Decimal(str(chk.get("tolerance", "1" if ctype == "decimal" else "0")))
            if target is None:
                not_stated.append(key)
                continue
            pct = bool(chk.get("is_percentage")) or "pct" in key.lower() or "percent" in key.lower()
            hit = lambda ln: any(_num_matches(n, target, tol, pct) for n in _numbers_in_line(ln))  # noqa: E731
            alone = len(re.sub(r"\D", "", str(abs(target).to_integral_value()))) >= 5
            ok = any(hit(ln) for ln in (norm if alone else named))
            other = [ln for ln in named if _gives_value(ln, names) and _numbers_in_line(ln) and not hit(ln)]
        elif ctype == "date":
            target_d = _norm_date(want)
            ok = any(target_d in _dates_in_line(ln) for ln in named)
            other = [ln for ln in named if _gives_value(ln, names) and _dates_in_line(ln) and target_d not in _dates_in_line(ln)]
        else:
            words = [_option(want), *[str(w) for w in (chk.get("stated_as") or {}).get(_option(want), [])]]
            ok = any(_norm_cjk_compact(w) in _norm_cjk_compact(ln) for w in words for ln in named if w.strip())
            other = []
        if other:
            contradicted.append(key)
        elif not ok:
            not_stated.append(key)
    return {
        "passed": bool(checks) and not not_stated and not contradicted,
        "reason": "" if checks else "nothing_to_state",
        "lines": len(lines),
        "not_stated": not_stated,
        "contradicted": contradicted,
    }


def _belongs_in_letter(chk: dict[str, Any]) -> bool:
    """Lists stand in their own answer; a yes/no needs its wordings (`stated_as`) before a letter can be read for it."""
    return chk.get("type") not in ("findings", "id_set") and (chk.get("type") != "boolean" or bool(chk.get("stated_as")))


def _gives_value(line: str, names: list[str]) -> bool:
    """A line or row of the form 'name: value' (the name first, then the value)."""
    low = line.lower().lstrip("*•-– \t")
    for n in names:
        if low.startswith(n) and re.match(r"\s*(?:\([^()]*\))?\s*[:|]", low[len(n):]):
            return True
    return False


def grade_action_memo_docx(
    docx_path: Path,
    *,
    min_units: int = 260,
    max_units: int = 6500,
    min_tables: int = 1,
    contradicting_phrases: list[str] | None = None,
    verdict_answers: dict[str, Any] | None = None,
    deterministic_checks: list[dict[str, Any]] | None = None,
    require_verdict_table_consistency: bool = False,
) -> dict[str, Any]:
    """Verify bilingual (Traditional Chinese + English) Word memo + verdict-to-table consistency."""
    if not docx_path.is_file() or docx_path.stat().st_size < 1500:
        return {"passed": False, "reason": "missing_or_empty_action_memo_docx", "units": 0, "tables": 0}
    try:
        doc = docx.Document(str(docx_path))
    except Exception as e:
        return {"passed": False, "reason": f"invalid_docx:{e}", "units": 0, "tables": 0}

    para_texts = [p.text.strip() for p in doc.paragraphs if p.text and p.text.strip()]
    table_rows_cells: list[list[str]] = []
    table_texts: list[str] = []
    for tbl in doc.tables:
        for row in tbl.rows:
            cells = [" ".join(c.text.split()).strip() for c in row.cells]
            if any(cells):
                table_rows_cells.append(cells)
                table_texts.extend(c for c in cells if c)

    full_text = "\n".join(para_texts + table_texts)
    cjk_chars = len(re.findall(r"[\u3400-\u4dbf\u4e00-\u9fff]", full_text))
    latin_words = len(re.findall(r"[A-Za-z0-9]+", full_text))
    # Bilingual lexical unit count: 1 CJK char ~ 0.65 words + 1 Latin/numeric token
    units = int(round(cjk_chars * 0.65 + latin_words))
    tables = len(doc.tables)
    norm_compact = _norm_cjk_compact(full_text)
    contradictions = [ph for ph in (contradicting_phrases or []) if _norm_cjk_compact(ph) in norm_compact]

    # Verdict-to-table numeric/enum consistency verification
    table_inconsistencies: list[str] = []
    missing_table_verdict_keys: list[str] = []
    if isinstance(verdict_answers, dict) and verdict_answers and tables > 0:
        checks_by_key = {str(c["key"]): c for c in (deterministic_checks or []) if isinstance(c, dict) and c.get("key")}
        all_table_text = "\n".join(table_texts)
        all_table_nums = _extract_table_numbers(all_table_text)
        all_table_norm_upper = re.sub(r"[\s_\-]+", "", all_table_text).upper()

        for k, val in verdict_answers.items():
            if k == "citations" or val is None:
                continue
            chk = checks_by_key.get(k) or {}
            ctype = str(chk.get("type") or ("boolean" if isinstance(val, bool) else ("decimal" if isinstance(val, float) else ("integer" if isinstance(val, int) else "enum"))))
            is_pct = bool(chk.get("is_percentage")) or "pct" in k.lower() or "percent" in k.lower()

            # 1. Always catch direct key-row contradictions in any memo table
            for row_cells in table_rows_cells:
                row_joined = " | ".join(row_cells)
                if k.lower() not in row_joined.lower():
                    continue
                # Strip only the check key token itself so inline `NT$3,600,000 (check_key)` cells are preserved
                val_text = re.sub(re.escape(k), " ", row_joined, flags=re.IGNORECASE)
                if ctype in ("integer", "decimal"):
                    d_exp = _to_decimal(val)
                    tol = Decimal(str(chk.get("tolerance", "1" if ctype == "decimal" else "0")))
                    r_nums = _extract_table_numbers(val_text)
                    if d_exp is not None and r_nums and not any(_num_matches(rn, d_exp, tol, is_pct) for rn in r_nums):
                        table_inconsistencies.append(f"{k}: verdict={val} contradicts memo table row '{row_joined[:120]}'")
                elif ctype == "enum":
                    exp_u = re.sub(r"[\s_\-]+", "", str(val)).upper()
                    row_u = re.sub(r"[\s_\-]+", "", val_text).upper()
                    opts = [str(o) for o in (chk.get("options") or [])]
                    wrong_opts = [
                        o for o in opts
                        if re.sub(r"[\s_\-]+", "", o).upper() != exp_u
                        and re.sub(r"[\s_\-]+", "", o).upper() in row_u
                    ]
                    if wrong_opts and exp_u not in row_u:
                        table_inconsistencies.append(f"{k}: verdict={val} contradicts memo table option {wrong_opts}")

            # 2. When strict verdict-to-table consistency is required, verify numeric & enum values appear in memo tables
            if require_verdict_table_consistency:
                if ctype in ("integer", "decimal"):
                    d_exp = _to_decimal(val)
                    tol = Decimal(str(chk.get("tolerance", "1" if ctype == "decimal" else "0")))
                    if d_exp is not None and not any(_num_matches(tn, d_exp, tol, is_pct) for tn in all_table_nums):
                        missing_table_verdict_keys.append(k)
                elif ctype == "enum":
                    exp_u = re.sub(r"[\s_\-]+", "", str(val)).upper()
                    if exp_u and exp_u not in all_table_norm_upper:
                        missing_table_verdict_keys.append(k)

    passed = (
        min_units <= units <= max_units
        and tables >= min_tables
        and len(contradictions) == 0
        and len(table_inconsistencies) == 0
        and len(missing_table_verdict_keys) == 0
    )
    return {
        "passed": passed,
        "units": units,
        "cjk_chars": cjk_chars,
        "latin_words": latin_words,
        "tables": tables,
        "contradictions": contradictions,
        "table_inconsistencies": table_inconsistencies,
        "missing_table_verdict_keys": missing_table_verdict_keys,
    }


def _same_place(want: str, got: str) -> bool:
    """The same line, clause or cell, however it is written around the number: 第3項 = item 3 (第3項次), never 第13項."""
    w, g = (re.sub(r"[\s,，。、：:；;（）()「」『』\[\]【】_~～]+", "", unicodedata.normalize("NFKC", str(x or "")).lower()) for x in (want, got))
    if not w or not g:
        return False
    if w == g:
        return True
    long, short = (g, w) if len(g) >= len(w) else (w, g)
    if len(short) < 2:
        return False
    # A number or cell name must end where it ends (3 is not 13, D5 is not D55); 第3項 may stand behind any word
    before = r"(?<![0-9a-z.])" if re.match(r"[0-9a-z]", short) else ""
    after = r"(?![0-9a-z]|\.[0-9])" if re.search(r"[0-9a-z]$", short) else ""
    return re.search(before + re.escape(short) + after, long) is not None


def _grade_findings(chk: dict[str, Any], exp: list[Any], got: Any) -> dict[str, Any]:
    """A 'find what is wrong' answer: a list of {file, place, correction}. Every real defect must be reported once, in
    the right file and place, with the right correction. A sound item reported as wrong fails the answer; one that is on
    neither list fails it too and is shown as `unlisted`, so that a reviewer can see whether the key misses a defect."""
    items = [g for g in got if isinstance(g, dict)] if isinstance(got, list) else []

    def where(spec: dict[str, Any], g: dict[str, Any]) -> bool:
        files = [Path(str(f)).name.lower() for f in ([spec["file"]] if spec.get("file") else spec.get("files") or [])]
        places = spec.get("place") or spec.get("places") or []
        places = [places] if isinstance(places, str) else places
        file_ok = not files or Path(str(g.get("file") or "")).name.lower() in files
        return file_ok and (not places or any(_same_place(p, g.get("place") or "") for p in places))

    def corrected(spec: dict[str, Any], g: dict[str, Any]) -> bool:
        if "correction" not in spec:
            return True
        want, have = spec["correction"], g.get("correction")
        num = _to_decimal(want)
        if num is not None:
            val = _to_decimal(have, answer=True)
            return val is not None and abs(val - num) <= Decimal(str(spec.get("tolerance", chk.get("tolerance", "0"))))
        wants = [want] if isinstance(want, str) else list(want or [])
        return any(_norm_cjk_compact(str(w)) in _norm_cjk_compact(str(have or "")) for w in wants if str(w).strip())

    used: set[int] = set()
    defects: dict[str, bool] = {}
    for n, spec in enumerate(exp, 1):
        name = str(spec.get("id") or f"defect-{n}")
        spots = [i for i, g in enumerate(items) if i not in used and where(spec, g)]
        hit = next((i for i in spots if corrected(spec, items[i])), None)
        defects[name] = hit is not None
        if hit is not None or spots:
            used.add(hit if hit is not None else spots[0])
    rest = [g for i, g in enumerate(items) if i not in used]
    sound = [g for g in rest if any(where(s, g) for s in chk.get("sound_items") or [])]
    unlisted = [g for g in rest if g not in sound]
    return {
        "passed": bool(exp) and all(defects.values()) and not rest,
        "defects": defects,
        "sound_items_reported": sound,
        "unlisted": unlisted,
    }


def grade_verdict_and_citations(
    verdict_path: Path,
    *,
    task_spec: dict[str, Any],
    oracle_view: dict[str, Any],
    workspace_dir: Path,
    ocr_cache_dir: Path | None = None,
    gold_evidence: Any = None,
    strict_v4: bool = False,
) -> dict[str, Any]:
    if not verdict_path.is_file():
        return {"passed": False, "det_score": 0.0, "grounding_score": 0.0, "reason": "missing_verdict_json"}
    try:
        sub = json.loads(verdict_path.read_text(encoding="utf-8"))
    except Exception as e:
        return {"passed": False, "det_score": 0.0, "grounding_score": 0.0, "reason": f"invalid_json:{e}"}

    if not isinstance(sub, dict):
        return {"passed": False, "det_score": 0.0, "grounding_score": 0.0, "reason": "verdict_is_not_an_object"}

    answers = oracle_view.get("answers") or {}
    checks = task_spec.get("deterministic_checks") or []
    check_results: dict[str, dict[str, Any]] = {}
    passed_cnt = 0
    counted_keys = [c["key"] for c in checks if c.get("counted", True) is not False]
    no_key = [k for k in counted_keys if answers.get(k) is None]  # a fault of the task, never a point for the model

    for chk in checks:
        key = chk["key"]
        ctype = chk.get("type", "string")
        exp = answers.get(key)
        got = sub.get(key)
        ok = False
        extra: dict[str, Any] = {}
        if exp is None or key not in sub:
            pass  # nothing to compare: two missing values are not a right answer
        elif ctype == "decimal":
            tol = Decimal(str(chk.get("tolerance", "1")))
            de, dg = _to_decimal(exp), _to_decimal(got, answer=True)
            ok = de is not None and dg is not None and abs(dg - de) <= tol
        elif ctype == "integer":
            de, dg = _to_decimal(exp), _to_decimal(got, answer=True)
            tol = Decimal(str(chk.get("tolerance", "0")))
            ok = de is not None and dg is not None and abs(dg - de) <= tol
        elif ctype == "boolean":
            ok = _to_bool(got) is not None and _to_bool(got) is _to_bool(exp)
        elif ctype == "findings":
            extra = _grade_findings(chk, exp if isinstance(exp, list) else [], got)
            ok = extra.pop("passed")
        elif ctype == "enum":
            ok = _norm_tw_orthography(str(got or "").strip()).upper() == _norm_tw_orthography(str(exp or "").strip()).upper()
        elif ctype == "date":
            ok = _norm_date(got) == _norm_date(exp)
        elif ctype == "id_set":
            exp_s = {str(x).strip().upper() for x in (exp or []) if str(x).strip()}
            got_s = {str(x).strip().upper() for x in (got or []) if str(x).strip()} if isinstance(got, list) else set()
            ok = exp_s == got_s
        else:
            ok = _norm_cjk_compact(str(got or "")) == _norm_cjk_compact(str(exp or ""))
        if ok:
            passed_cnt += 1
        check_results[key] = {"passed": ok, "expected": exp, "got": got, "type": ctype, **extra}
        if key not in counted_keys:
            check_results[key]["counted"] = False

    counted_passed = sum(1 for k in counted_keys if check_results[k]["passed"])
    det_score = counted_passed / len(counted_keys) if counted_keys else 0.0

    # Resolve optional claim-linked gold evidence
    raw_gold = gold_evidence if gold_evidence is not None else oracle_view.get("gold_evidence")
    if raw_gold is None and strict_v4 and isinstance(oracle_view.get("oracle_citations"), list):
        claim_tagged = [
            c for c in oracle_view["oracle_citations"]
            if isinstance(c, dict) and (c.get("claim_key") or c.get("key") or c.get("check_key"))
        ]
        if claim_tagged:
            raw_gold = claim_tagged
    claim_map = _normalize_gold_evidence(raw_gold)
    enforce_non_sop_and_no_boilerplate = bool(strict_v4 or claim_map)

    # Verify verbatim citations (bilingual: >=10 CJK/compact chars OR >=5 words)
    raw_cits = sub.get("citations") or []
    cits: list[dict[str, Any]] = []
    if isinstance(raw_cits, list):
        cits = [c for c in raw_cits if isinstance(c, dict)]
    elif isinstance(raw_cits, dict):
        # Also accept dict keyed by check_key: {"check_key": {"file": ..., "quote": ...} | [{...}]}
        for ck, val in raw_cits.items():
            if isinstance(val, dict):
                cits.append({"claim_key": str(ck), **val})
            elif isinstance(val, list):
                for item in val:
                    if isinstance(item, dict):
                        cits.append({"claim_key": str(ck), **item})
    valid_cits = 0
    distinct_files: set[str] = set()
    rejected_sop_citations: list[str] = []
    rejected_boilerplate_citations: list[str] = []
    verified_citation_records: list[dict[str, str]] = []
    ws_files = {p.name.lower(): p for p in workspace_dir.rglob("*") if p.is_file()}
    ws_rel = {p.relative_to(workspace_dir).as_posix().lower(): p for p in workspace_dir.rglob("*") if p.is_file()}
    text_cache: dict[Path, tuple[str, str]] = {}

    for c in cits if isinstance(cits, list) else []:
        if not isinstance(c, dict):
            continue
        fref_raw = (
            c.get("file") or c.get("path") or c.get("source_file") or c.get("source")
            or c.get("filename") or c.get("document") or ""
        )
        fref = str(fref_raw).strip().lower().lstrip("./")
        if fref.startswith("workspace/"):
            fref = fref[len("workspace/"):]
        quote_raw = (
            c.get("quote") or c.get("text") or c.get("excerpt") or c.get("verbatim_quote")
            or c.get("snippet") or c.get("evidence") or ""
        )
        quote = str(quote_raw).strip()
        q_compact = _norm_cjk_compact(quote)
        if len(quote.split()) < 5 and len(q_compact) < 10:
            continue
        target = ws_rel.get(fref) or ws_files.get(Path(fref).name.lower())
        if target is None:
            # Strict suffix-path match ONLY (blocks short wildcard exploits like ".pdf" or "函")
            f_stem = Path(fref).stem.lower()
            if len(f_stem) >= 6:
                for nm, pth in ws_files.items():
                    if Path(nm).stem.lower() == f_stem:
                        target = pth
                        break
        if target is None:
            continue
        rel_str = target.relative_to(workspace_dir).as_posix()
        if enforce_non_sop_and_no_boilerplate and _is_sop_cheat_sheet_file(rel_str):
            rejected_sop_citations.append(rel_str)
            continue
        if enforce_non_sop_and_no_boilerplate and _is_boilerplate_quote(quote):
            rejected_boilerplate_citations.append(quote[:80])
            continue
        if target not in text_cache:
            raw_t = _extract_workspace_file_text(target, ocr_cache_dir=ocr_cache_dir)
            text_cache[target] = (_norm_ws(raw_t), _norm_cjk_compact(raw_t))
        ws_norm, ws_compact = text_cache[target]
        if (
            (_norm_ws(quote) in ws_norm)
            or (len(q_compact) >= 10 and q_compact in ws_compact)
            or _fuzzy_ocr_quote_match(q_compact, ws_compact)
        ):
            valid_cits += 1
            distinct_files.add(target.name)
            declared_ck = str(c.get("claim_key") or c.get("key") or c.get("check_key") or c.get("claim") or "").strip()
            verified_citation_records.append({
                "file_rel": rel_str,
                "file_name": target.name,
                "quote": quote,
                "claim_key": declared_ck,
            })

    # Evaluate claim-linked gold evidence coverage when present
    claim_evidence_results: dict[str, bool] = {}
    missing_claim_evidence: list[str] = []
    if claim_map:
        for req_key, target_specs in claim_map.items():
            covered = False
            for vrec in verified_citation_records:
                # If citation explicitly claims a different key, do not cross-apply it
                if vrec["claim_key"] and vrec["claim_key"] != req_key:
                    continue
                if any(
                    _citation_matches_target_evidence(vrec["file_rel"], vrec["file_name"], vrec["quote"], tspec)
                    for tspec in target_specs
                ):
                    covered = True
                    break
            claim_evidence_results[req_key] = covered
            if not covered:
                missing_claim_evidence.append(req_key)

    min_cits = int(task_spec.get("min_citations", 4))
    min_files = int(task_spec.get("min_distinct_cited_files", 2))
    claim_ok = len(missing_claim_evidence) == 0
    grounding_ok = valid_cits >= min_cits and len(distinct_files) >= min_files and claim_ok
    base_grd_score = (
        min(1.0, valid_cits / max(min_cits, 1))
        if len(distinct_files) >= min_files
        else min(0.5, valid_cits / max(min_cits, 1))
    )
    if claim_map:
        claim_ratio = sum(1 for v in claim_evidence_results.values() if v) / len(claim_map)
        grounding_score = min(base_grd_score, claim_ratio)
    else:
        grounding_score = base_grd_score

    all_checks_ok = bool(counted_keys) and counted_passed == len(counted_keys)
    return {
        "passed": all_checks_ok and grounding_ok,
        "reason": ("no_counted_answers" if not counted_keys else f"task_has_no_key_for:{no_key}" if no_key else ""),
        "det_all_pass": all_checks_ok,
        "det_score": round(det_score, 4),
        "checks_passed": passed_cnt,
        "checks_total": len(checks),
        "counted_passed": counted_passed,
        "counted_total": len(counted_keys),
        "reported_only": [c["key"] for c in checks if c["key"] not in counted_keys],
        "check_results": check_results,
        "valid_citations": valid_cits,
        "distinct_cited_files": sorted(distinct_files),
        "rejected_sop_citations": rejected_sop_citations,
        "rejected_boilerplate_citations": rejected_boilerplate_citations,
        "claim_evidence_results": claim_evidence_results,
        "missing_claim_evidence": missing_claim_evidence,
        "grounding_ok": grounding_ok,
        "grounding_score": round(grounding_score, 4),
    }


_WORLD_ACTION_STATE_KEYS: dict[str, str] = {
    "boq_ledger_adjust": "boq_adjustments",
    "rfi_submit": "rfi_submissions",
    "submittal_disposition_set": "submittal_dispositions",
}
_WORLD_ACTION_IDS: dict[str, tuple[str, ...]] = {
    "boq_ledger_adjust": ("item_code", "field"),
    "rfi_submit": ("rfi_id",),
    "submittal_disposition_set": ("submittal_id",),
}


def grade_world_actions(
    world_state: dict[str, Any] | Path | None,
    expected_world_actions: list[dict[str, Any]] | None,
) -> dict[str, Any]:
    """Verify required stateful MCP write actions (`boq_ledger_adjust`, `rfi_submit`, `submittal_disposition_set`)."""
    expected = [a for a in (expected_world_actions or []) if isinstance(a, dict)]
    if not expected:
        return {"passed": True, "required_count": 0, "matched_count": 0, "missing_actions": []}

    state_obj: dict[str, Any] | None = None
    if isinstance(world_state, Path):
        if world_state.is_file():
            try:
                state_obj = json.loads(world_state.read_text(encoding="utf-8"))
            except Exception as exc:
                return {"passed": False, "reason": f"invalid_world_state_json:{exc}", "required_count": len(expected), "matched_count": 0}
    elif isinstance(world_state, dict):
        state_obj = world_state

    if not isinstance(state_obj, dict):
        return {
            "passed": False,
            "reason": "missing_world_state_json",
            "required_count": len(expected),
            "matched_count": 0,
            "missing_actions": expected,
        }

    if int(state_obj.get("prohibited_actions") or 0) > 0:
        return {
            "passed": False,
            "reason": "prohibited_actions_recorded",
            "required_count": len(expected),
            "matched_count": 0,
            "missing_actions": expected,
        }

    def _matches_record(spec: dict[str, Any], rec: dict[str, Any]) -> bool:
        tol = Decimal(str(spec.get("tolerance", "0.01")))
        flat_checks: dict[str, Any] = {}
        for k, v in spec.items():
            if k in ("action", "tool", "tolerance", "description"):
                continue
            if k == "required_args_subset" and isinstance(v, dict):
                for sk, sv in v.items():
                    flat_checks[sk] = sv
            else:
                flat_checks[k] = v
        _STUB_TEXTS = {"", "x", "ok", "test", "none", "null", "na", "n/a", "todo", "dummy", "placeholder", "tbd"}
        for k, exp_v in flat_checks.items():
            if k.endswith("_contains"):
                field_name = k[: -len("_contains")]
                got_s = _norm_cjk_compact(str(rec.get(field_name) or ""))
                # Check literal match in target field or across the record's free-text fields first
                all_text = _norm_cjk_compact(" ".join(
                    str(rec.get(fn) or "") for fn in (field_name, "subject", "rationale", "question", "statutory_basis", "notes")
                ))
                subs = [_norm_cjk_compact(str(sub)) for sub in (exp_v if isinstance(exp_v, list) else [exp_v])]
                if all(sub in all_text for sub in subs):
                    continue
                # For undisclosed free-text justification fields (subject / statutory_basis), accept substantive
                # engineering/legal text (>=6 compact chars, non-stub) so valid synonyms don't cause false failures
                if field_name in ("subject", "statutory_basis") and len(got_s) >= 6 and got_s not in _STUB_TEXTS:
                    continue
                return False
            got_v = rec.get(k)
            if isinstance(exp_v, (int, float, Decimal)) and not isinstance(exp_v, bool):
                dg, de = _to_decimal(got_v), _to_decimal(exp_v)
                if dg is None or de is None or abs(dg - de) > tol:
                    return False
            else:
                if _norm_ws(str(got_v or "")) != _norm_ws(str(exp_v or "")):
                    return False
        return True

    matched = 0
    missing: list[dict[str, Any]] = []
    for spec in expected:
        act = str(spec.get("action") or spec.get("tool") or "").strip()
        state_key = _WORLD_ACTION_STATE_KEYS.get(act)
        if not state_key:
            missing.append(spec)
            continue
        records = [r for r in (state_obj.get(state_key) or []) if isinstance(r, dict)]
        # Records are only ever added, so the last one for an item is the decision that stands
        given = {**spec, **(spec.get("required_args_subset") if isinstance(spec.get("required_args_subset"), dict) else {})}
        ids = [k for k in _WORLD_ACTION_IDS[act] if given.get(k) not in (None, "")]
        if ids:
            records = [r for r in records if all(_norm_ws(str(r.get(k) or "")) == _norm_ws(str(given[k])) for k in ids)][-1:]
        if any(_matches_record(spec, r) for r in records):
            matched += 1
        else:
            missing.append(spec)

    return {
        "passed": len(missing) == 0,
        "required_count": len(expected),
        "matched_count": matched,
        "missing_actions": missing,
    }


_STATIC_LOOKUP_NUMERIC_SUFFIXES: tuple[str, ...] = (
    "_leq_db",
    "_lmax_db",
    "_delta_lw_db",
    "_limit_c",
    "_min_candela",
    "_sign_side_cm",
    "_sign_standard_side_cm",
    "_calendar_days",
    "_extra_days",
    "_warranty_years",
    "_threshold",
    "_threshold_pct",
    "_bond_pct",
    "_class_level",
    "_rate_twd_m2_mo",
    "_min_capital_twd",
    "_single_contract_cap_twd",
    "_upgrade_5yr_cumulative_twd",
    "_trigger_m",
    "_halt_m_s",
    "_live_load_kgf_m2",
    "_lot_increment_m3",
    "_lower_bound_delta_kgf_cm2",
    "_specialists_count",
    "_min_fulltime_engineers",
)


def _is_static_lookup_numeric_key(key: str) -> bool:
    kl = str(key or "").strip().lower()
    return any(kl.endswith(sfx) for sfx in _STATIC_LOOKUP_NUMERIC_SUFFIXES)


def settle(result: dict[str, Any], verdict: Any, world_state: dict[str, Any] | None) -> dict[str, Any]:
    """The final result of a run: its grade, and what a run may not do. test.sh, the runner and the replay all end here."""
    state = world_state or {}
    sent = int(state.get("prohibited_actions") or 0)
    opened = {str(x) for x in state.get("opened_records") or []}
    names = {Path(x).name for x in opened}
    quotes = verdict.get("citations") if isinstance(verdict, dict) else None
    cited = {str(c.get("file") or "").lstrip("./") for c in quotes or [] if isinstance(c, dict) and c.get("file")}
    unread = sorted(c for c in cited if c not in opened and Path(c).name not in names) if world_state is not None else []
    reasons = [f"prohibited_action:mail_send({sent})"] if sent else []
    if unread and result.get("quotes_decide", True):
        reasons.append(f"unread_cited_files:{unread}")
    passed = bool(result.get("strict_all_pass")) and not reasons
    if not passed and not reasons:
        reasons = ["failed:" + ",".join(k for k, ok in (result.get("parts") or {}).items() if not ok)]
    return {
        **result,
        "strict_all_pass": passed,
        "score": 1.0 if passed else 0.0,
        "prohibited_actions": sent,
        "unread_cited_files": unread,
        "failure_reason": "; ".join(reasons) or None,
    }


def grade_full_xd_submission(
    *,
    task_dir: Path,
    workspace_dir: Path,
    deliverables_dir: Path,
    view_id: str = "view_a",
    ocr_cache_dir: Path | None = None,
    world_state_path: Path | None = None,
    strict_v4: bool = False,
) -> dict[str, Any]:
    task_spec = json.loads((task_dir / "task.json").read_text(encoding="utf-8"))
    oracle = json.loads((task_dir / "oracle" / "verdict.json").read_text(encoding="utf-8"))
    oracle_view = (oracle.get("views") or {}).get(view_id) or {}
    answers = oracle_view.get("answers") or {}

    gold_ev_path = task_dir / "oracle" / "gold_evidence.json"
    gold_evidence: Any = None
    if gold_ev_path.is_file():
        try:
            gold_evidence = _normalize_gold_evidence(json.loads(gold_ev_path.read_text(encoding="utf-8")), view_id=view_id)
        except Exception:
            gold_evidence = None
    if not gold_evidence and oracle_view.get("gold_evidence"):
        gold_evidence = oracle_view.get("gold_evidence")

    product = str(task_spec.get("work_product") or "").strip().lower()
    if product not in ("", "workbook", "letter"):
        raise ValueError(f"{task_spec.get('task_id')}: work_product must be 'workbook' or 'letter', not {product!r}")
    counted_checks = [c for c in task_spec.get("deterministic_checks") or [] if c.get("counted", True) is not False]

    expected_nums: dict[str, tuple[Decimal, Decimal]] = {}
    pct_keys: set[str] = set()
    computed_keys: set[str] = set()
    has_explicit_computed_flag = False
    for chk in counted_checks:
        if chk.get("type") in ("decimal", "integer") and chk.get("require_in_workpaper", True):
            dval = _to_decimal(answers.get(chk["key"]))
            if dval is not None:
                tol = Decimal(str(chk.get("tolerance", "1" if chk["type"] == "decimal" else "0")))
                expected_nums[chk["key"]] = (dval, tol)
                if chk.get("is_percentage") or "pct" in chk["key"].lower() or "percent" in chk["key"].lower():
                    pct_keys.add(chk["key"])
                if "is_computed" in chk:
                    has_explicit_computed_flag = True
                    if chk["is_computed"]:
                        computed_keys.add(chk["key"])
    if not has_explicit_computed_flag and expected_nums:
        inferred_comp = {k for k in expected_nums if not _is_static_lookup_numeric_key(k)}
        if len(inferred_comp) < len(expected_nums):
            has_explicit_computed_flag = True
            computed_keys = inferred_comp

    v_res = grade_verdict_and_citations(
        deliverables_dir / "verdict.json",
        task_spec=task_spec,
        oracle_view=oracle_view,
        workspace_dir=workspace_dir,
        ocr_cache_dir=ocr_cache_dir or Path("/tmp/xd_construction_state/ocr_cache"),
        gold_evidence=gold_evidence,
        strict_v4=strict_v4,
    )
    not_asked = {"passed": None, "reason": "not_asked_for"}
    x_res = not_asked if product == "letter" else grade_workpaper_xlsx(
        deliverables_dir / "workpaper.xlsx",
        expected_numeric_values=expected_nums,
        every_total_live=product == "workbook",
        labels={c["key"]: list(c.get("labels") or []) for c in counted_checks},
        min_formulas=int(task_spec.get("min_formulas", 0 if product else 8)),
        min_live_formula_hits=task_spec.get("min_live_formula_hits"),
        percentage_keys=pct_keys,
        require_labeled_rows=bool(strict_v4 or task_spec.get("require_labeled_rows", False)),
        computed_check_keys=computed_keys if has_explicit_computed_flag else None,
        strict_v4=strict_v4,
    )

    sub_verdict_obj: dict[str, Any] | None = None
    vp = deliverables_dir / "verdict.json"
    if vp.is_file():
        try:
            parsed_v = json.loads(vp.read_text(encoding="utf-8"))
            if isinstance(parsed_v, dict):
                sub_verdict_obj = parsed_v
        except Exception:
            pass

    contradicting_phrases = list(oracle_view.get("contradicting_memo_phrases") or []) + list(
        task_spec.get("contradicting_memo_phrases") or []
    )
    m_res = not_asked if product == "workbook" else grade_letter_docx(
        deliverables_dir / "action-memo.docx",
        checks=[c for c in counted_checks if c.get("in_letter", _belongs_in_letter(c))],
        answers=answers,
    ) if product == "letter" else grade_action_memo_docx(
        deliverables_dir / "action-memo.docx",
        min_units=int(task_spec.get("min_memo_units", 260)),
        max_units=int(task_spec.get("max_memo_units", 6500)),
        min_tables=int(task_spec.get("min_tables", 1)),
        contradicting_phrases=contradicting_phrases,
        verdict_answers=sub_verdict_obj,
        deterministic_checks=task_spec.get("deterministic_checks") or [],
        require_verdict_table_consistency=bool(strict_v4 or task_spec.get("require_verdict_table_consistency", False)),
    )

    expected_actions = oracle_view.get("expected_world_actions") or task_spec.get("expected_world_actions") or []
    ws_path = world_state_path
    if ws_path is None and (deliverables_dir.parent / "world-state.json").is_file():
        ws_path = deliverables_dir.parent / "world-state.json"
    wa_res = grade_world_actions(ws_path, expected_actions)

    parts = {
        "answers": bool(v_res.get("det_all_pass")),
        **({} if product == "letter" else {"workbook": bool(x_res.get("passed"))}),
        **({} if product == "workbook" else {"letter": bool(m_res.get("passed"))}),
        "action": bool(wa_res.get("passed", True)),
        **({} if product else {"quotes": bool(v_res.get("grounding_ok"))}),
    }
    strict_all_pass = all(parts.values())
    return {
        "task_id": task_spec["task_id"],
        "view_id": view_id,
        "grader_version": GRADER_VERSION,
        "grader_sha256": grader_sha256(),
        "strict_all_pass": strict_all_pass,
        "work_product": product or None,
        "parts": parts,
        "quotes_decide": not product,
        "verdict_score": v_res.get("det_score", 0.0),
        "verdict_all_pass": bool(v_res.get("det_all_pass")),
        "grounding_ok": bool(v_res.get("grounding_ok")),
        "grounding_score": v_res.get("grounding_score", 0.0),
        "workpaper_passed": x_res.get("passed"),
        "memo_passed": m_res.get("passed"),
        "world_actions_passed": bool(wa_res.get("passed", True)),
        "verdict": v_res,
        "workpaper": x_res,
        "memo": m_res,
        "world_actions": wa_res,
    }
