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
GRADER_VERSION = "4.1.1"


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


def _norm_cjk_compact(s: str) -> str:
    """Compact normalization using NFKC (fixes Taiwan PDF Kangxi/CJK compat glyphs) + punctuation strip."""
    t = unicodedata.normalize("NFKC", s or "").lower().replace("臺", "台")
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
        t_nums = re.findall(r"\d{2,}", t_compact)
        if t_nums and any(num not in q_compact for num in t_nums):
            return False
        from difflib import SequenceMatcher
        if SequenceMatcher(None, t_compact, q_compact).ratio() >= 0.45:
            return True
        return False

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


def _to_decimal(val: Any) -> Decimal | None:
    if val is None or isinstance(val, bool):
        return None
    if isinstance(val, (int, float, Decimal)):
        try:
            d = Decimal(str(val))
            return d if d.is_finite() else None
        except InvalidOperation:
            return None
    s = str(val).strip()
    s = re.sub(r"(?i)(?:ntd|nt\$|twd|\$|新臺幣|新台幣|元整|元|,|\s)", "", s)
    if s.startswith("(") and s.endswith(")"):
        s = "-" + s[1:-1]
    try:
        d = Decimal(s)
        return d if d.is_finite() else None
    except InvalidOperation:
        return None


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
) -> dict[str, Any]:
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
                        if _is_nontrivial_formula(raw_f):
                            formula_count += 1
                            if dval is not None:
                                formula_numeric_vals.append((dval, row_label_joined))
        wb_f.close()
        wb_v.close()

        def _row_accepts_key(key: str, row_label: str) -> bool:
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
                (v, lbl) for v, lbl in all_numeric_vals
                if key.lower() in lbl.lower()
            ] if require_labeled_rows else []
            explicit_live = [
                (v, lbl) for v, lbl in formula_numeric_vals
                if key.lower() in lbl.lower()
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

        passed = (
            len(error_cells) == 0
            and formula_count >= min_formulas
            and live_hits >= req_live_hits
            and all_present
        )
        return {
            "passed": passed,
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

    answers = oracle_view.get("answers") or {}
    checks = task_spec.get("deterministic_checks") or []
    check_results: dict[str, dict[str, Any]] = {}
    passed_cnt = 0

    for chk in checks:
        key = chk["key"]
        ctype = chk.get("type", "string")
        exp = answers.get(key)
        got = sub.get(key)
        ok = False
        if ctype == "decimal":
            tol = Decimal(str(chk.get("tolerance", "1")))
            de, dg = _to_decimal(exp), _to_decimal(got)
            ok = de is not None and dg is not None and abs(dg - de) <= tol
        elif ctype == "integer":
            de, dg = _to_decimal(exp), _to_decimal(got)
            tol = Decimal(str(chk.get("tolerance", "0")))
            ok = de is not None and dg is not None and abs(dg - de) <= tol
        elif ctype == "boolean":
            ok = isinstance(got, bool) and got is bool(exp)
        elif ctype == "enum":
            ok = str(got or "").strip().upper() == str(exp or "").strip().upper()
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
        check_results[key] = {"passed": ok, "expected": exp, "got": got, "type": ctype}

    det_score = passed_cnt / len(checks) if checks else 0.0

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
    cits = sub.get("citations") or []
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

    all_checks_ok = bool(checks) and passed_cnt == len(checks)
    return {
        "passed": all_checks_ok and grounding_ok,
        "det_all_pass": all_checks_ok,
        "det_score": round(det_score, 4),
        "checks_passed": passed_cnt,
        "checks_total": len(checks),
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
        for k, exp_v in flat_checks.items():
            if k.endswith("_contains"):
                field_name = k[: -len("_contains")]
                got_s = _norm_cjk_compact(str(rec.get(field_name) or ""))
                if isinstance(exp_v, list):
                    if not all(_norm_cjk_compact(str(sub)) in got_s for sub in exp_v):
                        return False
                else:
                    if _norm_cjk_compact(str(exp_v)) not in got_s:
                        return False
                continue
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
        records = state_obj.get(state_key) or []
        if any(isinstance(r, dict) and _matches_record(spec, r) for r in records):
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

    expected_nums: dict[str, tuple[Decimal, Decimal]] = {}
    pct_keys: set[str] = set()
    computed_keys: set[str] = set()
    has_explicit_computed_flag = False
    for chk in task_spec.get("deterministic_checks") or []:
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
    x_res = grade_workpaper_xlsx(
        deliverables_dir / "workpaper.xlsx",
        expected_numeric_values=expected_nums,
        min_formulas=int(task_spec.get("min_formulas", 8)),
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
    m_res = grade_action_memo_docx(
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

    strict_all_pass = bool(
        v_res.get("passed")
        and x_res.get("passed")
        and m_res.get("passed")
        and wa_res.get("passed", True)
    )
    return {
        "task_id": task_spec["task_id"],
        "view_id": view_id,
        "grader_version": GRADER_VERSION,
        "grader_sha256": grader_sha256(),
        "strict_all_pass": strict_all_pass,
        "verdict_score": v_res.get("det_score", 0.0),
        "verdict_all_pass": bool(v_res.get("det_all_pass")),
        "grounding_ok": bool(v_res.get("grounding_ok")),
        "grounding_score": v_res.get("grounding_score", 0.0),
        "workpaper_passed": bool(x_res.get("passed")),
        "memo_passed": bool(m_res.get("passed")),
        "world_actions_passed": bool(wa_res.get("passed", True)),
        "verdict": v_res,
        "workpaper": x_res,
        "memo": m_res,
        "world_actions": wa_res,
    }
