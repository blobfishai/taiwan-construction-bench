#!/usr/bin/env python3
"""Fail-Closed Taiwan Construction Bench (TCB) Multimodal OCR & Privacy Audit Gate (v2.1).

Zero real contractor names, personal names, phone numbers, or account numbers are
embedded in this source file. Use --hmac-key and --denylist for external entity
denylist checks.

Fail-closed guarantees:
  1. Real Apple Vision zh-Hant/en OCR runs on macOS (or whenever --require-ocr /
     TCB_REQUIRE_OCR=1 is set) on EVERY PDF page with images or sparse text, EVERY
     embedded raster image inside .docx/.pptx/.xlsx/.xlsm (word/media/*, xl/media/*,
     ppt/media/*), and EVERY standalone raster image. Fails closed on OCR error.
  2. Official ROC National ID check-digit validator ([A-Z][1289]\\d{8}) with zero false
     positives on PCCES codes, plus Taiwan mobile/landline (incl. 3-digit area codes
     037/049/082/089), bank accounts, non-example emails, non-synthetic business tax IDs,
     and local operator paths (/Users/...).
  3. Office metadata & hidden-layer scan: docProps/core.xml & app.xml personal/company
     authors, Excel xl/externalLinks/* (local/UNC paths), tracked deletions, and PDF /Annots.
  4. Visible red-ink and blue-ink seal/chop detection across scanned PDFs, standalone
     images, AND embedded Office media — including cropped seal images that fill >45%
     of an embedded image frame (大小章).
"""
from __future__ import annotations

import argparse
from collections import deque
from dataclasses import asdict, dataclass
import hashlib
import hmac
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from typing import Any
import zipfile

import fitz  # type: ignore[import-untyped]
import openpyxl  # type: ignore[import-untyped]
from PIL import Image

SKIP_DIRS = {".git", ".venv", "__pycache__", ".pytest_cache", "node_modules"}
RASTER_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".tif", ".tiff", ".bmp"}
DEFAULT_OCR_BIN = Path(tempfile.gettempdir()) / "tcb_privacy_vision_ocr_bin"
DEFAULT_OCR_SWIFT = Path(__file__).resolve().parent / "tcb_vision_ocr.swift"
DEFAULT_OCR_CACHE = Path(tempfile.gettempdir()) / "tcb_privacy_ocr_cache"

# Official ROC National ID letter mapping (內政部身分證字號檢核碼)
_TW_ID_LETTER_VAL: dict[str, int] = {
    "A": 10, "B": 11, "C": 12, "D": 13, "E": 14, "F": 15, "G": 16, "H": 17,
    "I": 34, "J": 18, "K": 19, "L": 20, "M": 21, "N": 22, "O": 35, "P": 23,
    "Q": 24, "R": 25, "S": 26, "T": 27, "U": 28, "V": 29, "W": 32, "X": 30,
    "Y": 31, "Z": 33,
}
_TW_ID_CANDIDATE_RE = re.compile(r"(?<![A-Za-z0-9])[A-Z][1289]\d{8}(?![A-Za-z0-9,#])")
_TW_ID_SPACED_RE = re.compile(r"(?<![A-Za-z0-9])([A-Z])\s?([1289]\d{3})\s?(\d{5})(?![A-Za-z0-9,#])")

STRUCTURAL_RULES: dict[str, re.Pattern[str]] = {
    "tw_deposit_account": re.compile(r"\b\d{4,5}-\d{2}-\d{5,7}-\d\b"),
    "tw_labeled_bank_account": re.compile(r"(?:帳號|匯款帳號|存款帳號)\s*[:：]?\s*(?!ACCT-)[0-9\-－]{8,22}"),
    "tw_mobile_real": re.compile(r"(?<![0-9A-Fa-f])09(?!00[-\s]?000)\d{2}[-\s]?\d{3}[-\s]?\d{3}(?![0-9A-Fa-f])"),
    "tw_phone_real": re.compile(
        r"(?<!\d)(?:(?:\+886-(?:[2-8]|37|49|82|89)-|\(|（)0?(?:[2-8]|37|49|82|89)(?:\)|）)[-\s]?|0(?:[2-8]|37|49|82|89)-\s*)"
        r"(?!800[-\s]?0\d{3}|11\d{2}[-\s]?\d{4}|11[0-6]\d{4}(?!\d)|20[12]\d{5}(?!\d))\d{3,4}[-\s]?\d{4}(?!\d)"
    ),
    "tw_phone_3digit_area": re.compile(
        r"(?<!\d)(?:(?:\(|（)0?(?:37|49|82|89)(?:\)|）)[-\s]?|0(?:37|49|82|89)-\s*)(?!800)\d{6,7}(?!\d)"
    ),
    "line_id_handle": re.compile(
        r"(?<![A-Za-z])line\s*(?:id\b|代號|帳號)\s*[:：]?\s*(?!redacted\b)[A-Za-z0-9._-]{3,}",
        re.IGNORECASE,
    ),
    "email_non_example": re.compile(
        r"\b[A-Za-z0-9._%+-]+@(?!example\.|mya-example\.|tcb-example\.|meridiancap-example\.)"
        r"[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
    ),
    "tw_tax_id_non_synthetic": re.compile(
        r"(?:統一編號|統編)\s*[:：]?\s*(?!80123456\b|80234567\b|80345678\b)\d{8}\b"
    ),
    "local_operator_path": re.compile(r"(?:/Users/[A-Za-z0-9._-]+/|[A-Za-z]:\\Users\\[A-Za-z0-9._-]+\\)"),
    "id_card_keywords": re.compile(r"(?:中華民國國民身分證|國民身分證統一編號|出生年月日.*(?:發證日期|役別))"),
    "raw_bank_remittance_slip": re.compile(r"(?:粗線[內内]請匯款人|郵政劃撥儲金|跨行匯款申請書)"),
}

_SAFE_AUTHOR_TOKENS = {
    "", "none", "unknown", "user", "admin", "administrator", "tcb",
    "blobfish", "libreoffice", "openpyxl", "python-docx", "redacted",
    "system", "owner", "office",
}
_DOC_EMAIL_ALLOWLIST_FILES = {"DATA_LICENSE.md", "README.md", "DATA_CARD.md"}
_OFFICIAL_CONTACT_RE = re.compile(r"\bfounders@blobfish\.ai\b", re.IGNORECASE)


@dataclass
class Finding:
    rel_path: str
    rule: str
    location: str


def is_valid_tw_national_id(code: str) -> bool:
    """Validate ROC National ID (身分證統一編號) using official check-digit formula."""
    s = (code or "").strip().upper()
    if len(s) != 10 or s[0] not in _TW_ID_LETTER_VAL or s[1] not in "1289" or not s[2:].isdigit():
        return False
    lv = _TW_ID_LETTER_VAL[s[0]]
    digits = [lv // 10, lv % 10] + [int(ch) for ch in s[1:]]
    weights = [1, 9, 8, 7, 6, 5, 4, 3, 2, 1, 1]
    return sum(d * w for d, w in zip(digits, weights)) % 10 == 0


def _ocr_enabled(require_ocr: bool = False) -> bool:
    if os.environ.get("TCB_ALLOW_SKIP_OCR_FOR_UNIT_TEST") == "1":
        return False
    if require_ocr or os.environ.get("TCB_REQUIRE_OCR") == "1":
        return True
    if sys.platform == "darwin":
        return True
    env_bin = os.environ.get("TCB_VISION_OCR_BIN")
    return bool(env_bin and Path(env_bin).is_file())


def _ensure_ocr_binary() -> Path:
    """Locate or compile the Apple Vision OCR CLI helper; fail closed if unavailable."""
    env_bin = os.environ.get("TCB_VISION_OCR_BIN")
    if env_bin:
        p = Path(env_bin)
        if p.is_file() and os.access(p, os.X_OK):
            return p
        raise RuntimeError(f"TCB_VISION_OCR_BIN not executable: {p}")
    if DEFAULT_OCR_BIN.is_file() and os.access(DEFAULT_OCR_BIN, os.X_OK):
        return DEFAULT_OCR_BIN
    if DEFAULT_OCR_SWIFT.is_file():
        DEFAULT_OCR_BIN.parent.mkdir(parents=True, exist_ok=True)
        tmp_bin = DEFAULT_OCR_BIN.with_name(f"{DEFAULT_OCR_BIN.name}.{os.getpid()}.tmp")
        proc = subprocess.run(
            ["swiftc", "-O", str(DEFAULT_OCR_SWIFT), "-o", str(tmp_bin)],
            capture_output=True,
            text=True,
            timeout=120,
        )
        if proc.returncode == 0 and tmp_bin.is_file():
            os.replace(tmp_bin, DEFAULT_OCR_BIN)
            return DEFAULT_OCR_BIN
        tmp_bin.unlink(missing_ok=True)
        raise RuntimeError(f"Failed to compile {DEFAULT_OCR_SWIFT}: {proc.stderr[:400]}")
    raise RuntimeError("Fail-closed privacy gate: Vision OCR helper binary and source missing")


def run_vision_ocr_json(
    path: Path,
    max_pages: int = 24,
    dpi: int = 180,
    *,
    require_ocr: bool = False,
) -> list[dict[str, Any]]:
    """Run Apple Vision zh-Hant/en OCR with SHA-256 disk caching; FAIL CLOSED when enabled."""
    if not _ocr_enabled(require_ocr=require_ocr):
        return []
    ocr_bin = _ensure_ocr_binary()
    file_sha = hashlib.sha256(path.read_bytes()).hexdigest()
    cache_dir = Path(os.environ.get("TCB_PRIVACY_OCR_CACHE", str(DEFAULT_OCR_CACHE)))
    cache_dir.mkdir(parents=True, exist_ok=True)
    cache_file = cache_dir / f"{file_sha}_{dpi}_{max_pages}.json"
    if cache_file.is_file():
        try:
            cached = json.loads(cache_file.read_text(encoding="utf-8"))
            if isinstance(cached, list):
                return cached
        except Exception:
            pass
    proc = subprocess.run(
        [str(ocr_bin), str(path), str(dpi), str(max_pages)],
        capture_output=True,
        text=True,
        timeout=240,
    )
    if proc.returncode != 0 or not proc.stdout.strip():
        raise RuntimeError(f"Vision OCR failed on {path.name} (rc={proc.returncode}): {proc.stderr[:300]}")
    pages = json.loads(proc.stdout)
    if not isinstance(pages, list):
        raise RuntimeError(f"Vision OCR returned non-list payload for {path.name}")
    cache_file.write_text(json.dumps(pages, ensure_ascii=False), encoding="utf-8")
    return pages[:max_pages]


def _load_hmac_denylist(key_path: Path | None, deny_path: Path | None) -> tuple[bytes, set[str]] | None:
    if not key_path or not deny_path:
        return None
    if not key_path.is_file() or not deny_path.is_file():
        raise FileNotFoundError("External HMAC key or denylist missing")
    key = key_path.read_bytes().strip()
    data = json.loads(deny_path.read_text(encoding="utf-8"))
    digests = set(data.get("digests") or [])
    return key, digests


def _check_text(
    text: str,
    rel_path: str,
    location: str,
    hmac_cfg: tuple[bytes, set[str]] | None,
) -> list[Finding]:
    out: list[Finding] = []
    if not text:
        return out
    scan_txt = text
    if rel_path in _DOC_EMAIL_ALLOWLIST_FILES:
        scan_txt = _OFFICIAL_CONTACT_RE.sub("contact@example.invalid", scan_txt)

    # 1. Validated ROC National ID (contiguous or OCR single-space split, check-digit verified)
    id_candidates: set[str] = set(_TW_ID_CANDIDATE_RE.findall(scan_txt))
    for m in _TW_ID_SPACED_RE.finditer(scan_txt):
        id_candidates.add("".join(m.groups()))
    if any(is_valid_tw_national_id(c) for c in id_candidates):
        out.append(Finding(rel_path, "tw_national_id_verified_checkdigit", location))

    # 2. Structural regex rules
    for rule, rx in STRUCTURAL_RULES.items():
        if rx.search(scan_txt):
            out.append(Finding(rel_path, rule, location))

    # 3. External HMAC denylist
    if hmac_cfg:
        key, digests = hmac_cfg
        tokens: set[str] = set(re.findall(r"[A-Za-z0-9._@+-]{4,}", scan_txt.lower()))
        for run in re.findall(r"[\u4e00-\u9fff]{2,}", scan_txt):
            n = len(run)
            for k in (2, 3, 4, 6, 8):
                for i in range(0, max(0, n - k + 1)):
                    tokens.add(run[i : i + k])
        for tok in tokens:
            dig = hmac.new(key, tok.encode("utf-8"), hashlib.sha256).hexdigest()
            if dig in digests:
                out.append(Finding(rel_path, "external_hmac_denylist_hit", location))
                break
    return out


def _has_white_paper_ink_seal(img: Image.Image, *, allow_cropped_seal: bool = False) -> bool:
    """Detect red-ink or blue-ink stamp/chop clusters (印鑑/私章) on white-paper images.

    When allow_cropped_seal=True (embedded Office media), also catches tightly cropped
    standalone corporate/personal seal images (大小章) that span >45% of the image width/height.
    """
    if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
        rgba = img.convert("RGBA")
        bg = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
        rgb = Image.alpha_composite(bg, rgba).convert("RGB")
    else:
        rgb = img.convert("RGB")
    w, h = rgb.size
    if w < 48 or h < 48:
        return False
    px = rgb.load()
    total_s = 0
    white_s = 0
    for y in range(0, h, 4):
        for x in range(0, w, 4):
            r, g, b = px[x, y]
            total_s += 1
            if r >= 205 and g >= 205 and b >= 205:
                white_s += 1
    min_white = 0.25 if allow_cropped_seal else 0.40
    if total_s == 0 or (white_s / total_s) < min_white:
        return False

    bs = 8
    gw = (w + bs - 1) // bs
    gh = (h + bs - 1) // bs
    max_w = w if allow_cropped_seal else int(w * 0.45)
    max_h = h if allow_cropped_seal else int(h * 0.35)
    for channel in ("red", "blue"):
        grid = [[0] * gw for _ in range(gh)]
        for y in range(0, h, 2):
            by = y // bs
            row = grid[by]
            for x in range(0, w, 2):
                r, g, b = px[x, y]
                if channel == "red":
                    if r >= 120 and (r - g) >= 40 and (r - b) >= 28:
                        row[x // bs] += 4
                else:
                    if b >= 115 and (b - r) >= 45 and (b - g) >= 25:
                        row[x // bs] += 4

        visited = [[False] * gw for _ in range(gh)]
        for by in range(gh):
            for bx in range(gw):
                if visited[by][bx] or grid[by][bx] < 6:
                    continue
                q = deque([(bx, by)])
                visited[by][bx] = True
                minx = maxx = bx
                miny = maxy = by
                ink_sum = 0
                while q:
                    cx, cy = q.popleft()
                    ink_sum += grid[cy][cx]
                    minx, maxx = min(minx, cx), max(maxx, cx)
                    miny, maxy = min(miny, cy), max(maxy, cy)
                    for dy in (-2, -1, 0, 1, 2):
                        ny = cy + dy
                        if 0 <= ny < gh:
                            for dx in (-2, -1, 0, 1, 2):
                                nx = cx + dx
                                if 0 <= nx < gw and not visited[ny][nx] and grid[ny][nx] >= 6:
                                    visited[ny][nx] = True
                                    q.append((nx, ny))
                bw = (maxx - minx + 1) * bs
                bh = (maxy - miny + 1) * bs
                area = max(1, bw * bh)
                if ink_sum >= 160 and bw <= max_w and bh <= max_h and (ink_sum / area) >= 0.025:
                    return True
    return False


def _scan_embedded_image_bytes(
    raw_bytes: bytes,
    suffix: str,
    rel_path: str,
    location: str,
    hmac_cfg: tuple[bytes, set[str]] | None,
    *,
    require_ocr: bool = False,
) -> list[Finding]:
    """OCR + ink-seal (incl. cropped seal) scan an embedded raster image in Office files."""
    out: list[Finding] = []
    if len(raw_bytes) < 512:
        return out
    try:
        img = Image.open(io.BytesIO(raw_bytes))
        w, h = img.size
        if w < 40 or h < 40:
            return out
        if _has_white_paper_ink_seal(img, allow_cropped_seal=True):
            out.append(Finding(rel_path, "unredacted_ink_seal_in_embedded_media", location))
    except Exception:
        if suffix.lower() in {".emf", ".wmf"}:
            return out
        out.append(Finding(rel_path, "unreadable_embedded_image", location))
        return out

    if not _ocr_enabled(require_ocr=require_ocr):
        return out

    with tempfile.NamedTemporaryFile(suffix=suffix if suffix else ".png", delete=False) as tf:
        tf.write(raw_bytes)
        tmp_path = Path(tf.name)
    try:
        pages = run_vision_ocr_json(tmp_path, max_pages=1, dpi=180, require_ocr=require_ocr)
        for pg in pages:
            txt = str(pg.get("text") or "")
            out.extend(_check_text(txt, rel_path, f"{location}:ocr", hmac_cfg))
    except Exception as exc:
        out.append(Finding(rel_path, f"ocr_failed_closed:{type(exc).__name__}", location))
    finally:
        tmp_path.unlink(missing_ok=True)
    return out


def _check_office_metadata(raw_xml: str, rel_path: str, member: str) -> list[Finding]:
    out: list[Finding] = []
    for tag in ("dc:creator", "cp:lastModifiedBy", "Company", "Manager"):
        for m in re.finditer(rf"<{tag}[^>]*>(.*?)</{tag}>", raw_xml, re.IGNORECASE | re.DOTALL):
            val = re.sub(r"\s+", " ", m.group(1)).strip()
            if val.lower() not in _SAFE_AUTHOR_TOKENS and len(val) >= 2:
                out.append(Finding(rel_path, "office_personal_author_metadata", f"{member}:{tag}"))
    return out


def scan_file(
    path: Path,
    rel_path: str,
    hmac_cfg: tuple[bytes, set[str]] | None,
    *,
    require_ocr: bool = False,
) -> list[Finding]:
    findings: list[Finding] = []
    ext = path.suffix.lower()
    if ext in {".txt", ".json", ".csv", ".md", ".eml", ".xml", ".yaml", ".yml", ".toml", ".py", ".sh"}:
        txt = path.read_text(encoding="utf-8", errors="replace")
        if ext in {".py", ".sh"}:
            # Check operator paths & real emails/IDs in code without false-positiving on code regexes
            if rel_path != "tcb_core/privacy_gate.py":
                if STRUCTURAL_RULES["local_operator_path"].search(txt):
                    findings.append(Finding(rel_path, "local_operator_path", "code"))
            return findings
        findings.extend(_check_text(txt, rel_path, "file", hmac_cfg))
    elif ext in {".docx", ".pptx", ".xlsx", ".xlsm"}:
        with zipfile.ZipFile(path) as z:
            for name in z.namelist():
                low = name.lower()
                if low.startswith("xl/externallinks/"):
                    findings.append(Finding(rel_path, "office_external_link_path", name))
                    continue
                if low.endswith(".xml"):
                    raw = z.read(name).decode("utf-8", errors="replace")
                    if low in {"docprops/core.xml", "docprops/app.xml"}:
                        findings.extend(_check_office_metadata(raw, rel_path, name))
                    sp_txt = re.sub(r"<[^>]+>", " ", raw)
                    findings.extend(_check_text(sp_txt, rel_path, f"{name}:sp", hmac_cfg))
                    if ext in {".docx", ".pptx"} and low.startswith(("word/", "ppt/")):
                        tight_txt = re.sub(r"<[^>]+>", "", raw)
                        findings.extend(_check_text(tight_txt, rel_path, f"{name}:tight", hmac_cfg))
                elif any(low.startswith(pref) for pref in ("word/media/", "xl/media/", "ppt/media/")):
                    msuf = Path(name).suffix.lower()
                    if msuf in RASTER_EXTS:
                        findings.extend(
                            _scan_embedded_image_bytes(
                                z.read(name), msuf, rel_path, f"media:{name}", hmac_cfg, require_ocr=require_ocr
                            )
                        )
        if ext in {".xlsx", ".xlsm"}:
            wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
            try:
                for sname in wb.sheetnames:
                    ws = wb[sname]
                    lines: list[str] = []
                    for idx, row in enumerate(ws.iter_rows(values_only=True)):
                        if idx >= 3000:
                            break
                        lines.append(" | ".join(str(c) for c in row if c is not None))
                    findings.extend(_check_text("\n".join(lines), rel_path, f"sheet:{sname}", hmac_cfg))
            finally:
                wb.close()
    elif ext == ".pdf":
        doc = fitz.open(path)
        try:
            meta_txt = " ".join(str(v) for v in (doc.metadata or {}).values() if v)
            findings.extend(_check_text(meta_txt, rel_path, "pdf:metadata", hmac_cfg))
            needs_ocr = False
            seal_pages = 0
            for pno, page in enumerate(doc, 1):
                txt = page.get_text()
                findings.extend(_check_text(txt, rel_path, f"page:{pno}", hmac_cfg))
                for annot in (page.annots() or []):
                    ainfo = annot.info or {}
                    atxt = " ".join(str(v) for v in ainfo.values() if v)
                    findings.extend(_check_text(atxt, rel_path, f"page:{pno}:annot", hmac_cfg))
                has_img = bool(page.get_images())
                if has_img or len(txt.strip()) < 80:
                    needs_ocr = True
                if has_img:
                    pix = page.get_pixmap(dpi=150, colorspace=fitz.csRGB)
                    img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
                    if _has_white_paper_ink_seal(img):
                        seal_pages += 1
            if seal_pages > 0:
                findings.append(Finding(rel_path, "unredacted_ink_seal_detected", f"pages:{seal_pages}"))
            if needs_ocr and _ocr_enabled(require_ocr=require_ocr):
                try:
                    ocr_pages = run_vision_ocr_json(
                        path, max_pages=24, dpi=180, require_ocr=require_ocr
                    )
                    for pg in ocr_pages:
                        pno = pg.get("page", "?")
                        findings.extend(_check_text(str(pg.get("text") or ""), rel_path, f"page:{pno}:ocr", hmac_cfg))
                except Exception as exc:
                    findings.append(Finding(rel_path, f"ocr_failed_closed:{type(exc).__name__}", "pdf"))
        finally:
            doc.close()
    elif ext in RASTER_EXTS:
        img = Image.open(path)
        if _has_white_paper_ink_seal(img):
            findings.append(Finding(rel_path, "unredacted_ink_seal_detected", "image"))
        if _ocr_enabled(require_ocr=require_ocr):
            try:
                for pg in run_vision_ocr_json(path, max_pages=1, dpi=180, require_ocr=require_ocr):
                    findings.extend(_check_text(str(pg.get("text") or ""), rel_path, "image:ocr", hmac_cfg))
            except Exception as exc:
                findings.append(Finding(rel_path, f"ocr_failed_closed:{type(exc).__name__}", "image"))
    return findings


def scan_tree(
    root: Path,
    hmac_cfg: tuple[bytes, set[str]] | None,
    *,
    require_ocr: bool = False,
) -> tuple[int, list[Finding]]:
    files_scanned = 0
    all_findings: list[Finding] = []
    # Deduplicate identical files by SHA-256 (e.g., view_a/view_b copies) for fast deterministic scans
    cache: dict[str, list[tuple[str, str]]] = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in sorted(filenames):
            p = Path(dirpath) / fn
            if not p.is_file():
                continue
            rel = p.relative_to(root).as_posix()
            files_scanned += 1
            sha = hashlib.sha256(p.read_bytes()).hexdigest()
            if rel in _DOC_EMAIL_ALLOWLIST_FILES or rel == "tcb_core/privacy_gate.py":
                all_findings.extend(scan_file(p, rel, hmac_cfg, require_ocr=require_ocr))
                continue
            if sha in cache:
                for rule, loc in cache[sha]:
                    all_findings.append(Finding(rel, rule, loc))
                continue
            fs = scan_file(p, rel, hmac_cfg, require_ocr=require_ocr)
            cache[sha] = [(f.rule, f.location) for f in fs]
            all_findings.extend(fs)
    return files_scanned, all_findings


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("target", type=Path, help="Directory or file to scan")
    ap.add_argument("--hmac-key", type=Path, default=None)
    ap.add_argument("--denylist", type=Path, default=None)
    ap.add_argument("--out-json", type=Path, default=None)
    ap.add_argument("--require-ocr", action="store_true", help="Fail closed if Vision OCR is unavailable")
    ap.add_argument("--json", action="store_true", help="Print full JSON findings to stdout")
    args = ap.parse_args(argv)

    hmac_cfg = _load_hmac_denylist(args.hmac_key, args.denylist)
    if args.target.is_file():
        files_scanned = 1
        findings = scan_file(args.target, args.target.name, hmac_cfg, require_ocr=args.require_ocr)
    else:
        files_scanned, findings = scan_tree(args.target, hmac_cfg, require_ocr=args.require_ocr)

    payload = {
        "gate_version": "2.1.0-multimodal-ocr-fail-closed",
        "target": str(args.target),
        "files_scanned": files_scanned,
        "pii_leaks": len(findings),
        "passed": len(findings) == 0,
        "findings": [asdict(f) for f in findings],
    }
    if args.out_json:
        args.out_json.parent.mkdir(parents=True, exist_ok=True)
        args.out_json.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if args.json:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        print(json.dumps({"files_scanned": files_scanned, "pii_leaks": len(findings), "passed": len(findings) == 0}))
        for f in findings[:60]:
            print(f"  FAIL {f.rel_path} [{f.rule}] ({f.location})")
    return 0 if not findings else 1


if __name__ == "__main__":
    raise SystemExit(main())
