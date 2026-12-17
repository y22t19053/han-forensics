# SPDX-License-Identifier: AGPL-3.0-only
"""Blade 1 — Computational Codicology & IIIF Archival Triage.

Detects:
  1. Cross-Shelfmark Shattered Joins (normalizing chaotic museum shelfmarks such as
     'Or 45' vs 'Or Chinese, 45(i)' and 'Or 53' vs 'Or (Chinese) 53').
  2. False-Manuscript Tags (woodblock prints, stone-stele ink rubbings, newspapers,
     Japanese woodblock editions, and publisher colophons prefixed 'Chinese manuscript').
  3. Cross-Decade Duplicate Leaf Scans via 256-bit inner-crop perceptual dHash
     (catching B&W microfilm L0020xxx vs modern color L0050xxx rescans of the exact
     same physical leaf, e.g., Wellcome L0050539 == L0020660).
  4. Stone-Stele Ink-Rubbing (白字黑底石刻拓本) dark-ground luminance signatures.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np
from PIL import Image


PRINT_KEYWORDS = (
    "published",
    "blockprint",
    "new engraving",
    "newly engraved",
    "japanese edition",
    "newspaper",
    "printed",
    "mo-hai shu-kuan",
    "almanac published",
    "new edition",
)

DATE_REGEX = re.compile(r"\b(1[1-9]\d{2}|20[0-2]\d)\b")
KUANG_HSU_REGEX = re.compile(r"kuang-hsu\s+(\d+)", re.IGNORECASE)


@dataclass(frozen=True)
class TriageRecord:
    work_id: str
    miro_id: str
    raw_shelfmark: str
    canonical_shelfmark: str
    wellcome_title: str
    medium_audit: str
    join_group_size: int
    extracted_year_hint: str
    iiif_image_url: str
    wellcome_work_url: str
    curatorial_flag: str


def canonicalize_wellcome_shelfmark(idents: Sequence[str], work_id: str) -> Tuple[str, str]:
    """Return (raw_shelfmark, canonical_physical_key) collapsing museum shelfmark variants."""
    non_miro = [x.strip() for x in idents if not re.match(r"^L\d{6,8}$", x.strip())]
    if not non_miro:
        return (f"UNNUMBERED:{work_id}", f"UNNUMBERED:{work_id}")
    raw = non_miro[0]
    cleaned = raw.lower()
    cleaned = re.sub(r"\bor\b", "", cleaned)
    cleaned = re.sub(r"\(chinese\)|chinese|\bms\b", "", cleaned)
    cleaned = re.sub(r"[,\s]+", " ", cleaned).strip()
    # Collapse trailing leaf/part suffixes like '10i' -> '10', '45(i)' -> '45'
    # while keeping genuinely distinct sub-volumes like '23c', '68i (iv)', '167 (i)' clear:
    m_num_only = re.match(r"^(\d+)\s*(?:i|\(i\))?$", cleaned)
    if m_num_only:
        return (raw, f"OR_CHINESE_{m_num_only.group(1)}")
    token = re.sub(r"[^a-z0-9]+", "_", cleaned).strip("_").upper()
    return (raw, f"OR_CHINESE_{token}")


def extract_date_hint_from_notes(title: str, desc: str) -> str:
    """Recover explicit dates buried in legacy prose notes when structured dates=[]."""
    blob = f"{title}\n{desc}"
    m_kh = KUANG_HSU_REGEX.search(blob)
    if m_kh:
        yr = 1874 + int(m_kh.group(1))
        return f"{yr} (Kuang-hsu {m_kh.group(1)})"
    years = [int(y) for y in DATE_REGEX.findall(blob)]
    # Exclude author birth-death spans in braces like {709-785} or {1768-1831}
    cleaned_blob = re.sub(r"\{\d{3,4}\s*-\s*\d{3,4}\}", "", blob)
    pub_years = [int(y) for y in DATE_REGEX.findall(cleaned_blob)]
    if pub_years:
        return "/".join(str(y) for y in sorted(set(pub_years)))
    if years:
        return f"author_span_only:{'/'.join(str(y) for y in sorted(set(years)))}"
    return ""


def classify_catalog_contradiction(title: str, desc: str) -> Tuple[str, str]:
    """Detect self-contradictory 'Chinese manuscript' prefixes from catalog metadata."""
    low = f"{title} || {desc}".lower()
    if "newspaper" in low:
        return ("PRINTED_NEWSPAPER_MISLABELLED_AS_MS", "Title prefixes 'Chinese manuscript' onto a printed newspaper gazette")
    if "japanese edition" in low:
        return ("JAPANESE_PRINT_MISLABELLED_AS_CHINESE_MS", "Japanese woodblock edition prefixed 'Chinese manuscript'")
    if "mo-hai shu-kuan" in title.lower():
        return ("PUBLISHER_COLOPHON_MISTAKEN_FOR_MS_TITLE", "Publisher imprint (江蘇上海墨海書館) catalogued as manuscript title")
    if "ch'ung-chien" in title.lower() or "sh'ung-chien" in low:
        return ("WOODBLOCK_REENGRAVING_MISLABELLED_AS_MS", "Title contains 重鐫 (re-engraved woodblock) yet tagged manuscript")
    for kw in PRINT_KEYWORDS:
        if kw in low:
            return ("PRINT_NOTE_CONTRADICTS_MS_TITLE", f"Legacy note states '{kw}' while title claims 'Chinese manuscript'")
    if re.search(r"chinese manuscript,\s*number\s*\d+", title.lower()) or "first page of chinese manuscript" in title.lower():
        return ("BLIND_ANONYMOUS_SHELFMARK_LEAF", "Zero title/author/date; single leaf or shattered multi-record entry")
    return ("REQUIRES_VISUAL_IIIF_VERIFICATION", "Terse catalog entry; physical medium & date require IIIF image audit")


def triage_wellcome_manifest(records: Sequence[dict]) -> Tuple[List[TriageRecord], Dict[str, object]]:
    """Run deterministic metadata + cross-shelfmark join triage across Wellcome records."""
    grouped: Dict[str, List[dict]] = {}
    parsed_keys: Dict[str, Tuple[str, str]] = {}
    for rec in records:
        wid = rec["work_id"]
        raw_s, canon_s = canonicalize_wellcome_shelfmark(rec.get("idents", []), wid)
        parsed_keys[wid] = (raw_s, canon_s)
        grouped.setdefault(canon_s, []).append(rec)

    out: List[TriageRecord] = []
    for rec in records:
        wid = rec["work_id"]
        miro = rec.get("miro", "")
        raw_s, canon_s = parsed_keys[wid]
        title = rec.get("title", "").strip()
        desc = rec.get("desc", "").strip()
        medium_audit, flag = classify_catalog_contradiction(title, desc)
        yr_hint = extract_date_hint_from_notes(title, desc)
        gsize = len(grouped[canon_s])
        if gsize > 1:
            flag = f"JOIN_GROUP({canon_s}: {gsize} records) | {flag}"
        out.append(
            TriageRecord(
                work_id=wid,
                miro_id=miro,
                raw_shelfmark=raw_s,
                canonical_shelfmark=canon_s,
                wellcome_title=title,
                medium_audit=medium_audit,
                join_group_size=gsize,
                extracted_year_hint=yr_hint,
                iiif_image_url=f"https://iiif.wellcomecollection.org/image/{miro}/full/full/0/default.jpg",
                wellcome_work_url=f"https://wellcomecollection.org/works/{wid}",
                curatorial_flag=flag,
            )
        )

    join_groups = {k: [r["work_id"] for r in v] for k, v in grouped.items() if len(v) > 1}
    summary = {
        "total_catalog_records": len(records),
        "distinct_physical_shelfmarks": len(grouped),
        "shattered_join_groups_count": len(join_groups),
        "shattered_records_collapsible": sum(len(v) - 1 for v in join_groups.values()),
        "join_groups": join_groups,
    }
    return out, summary


def compute_inner_dhash(image_path: Path | str, hash_size: int = 16, border_crop: float = 0.08) -> np.ndarray:
    """Compute 256-bit difference hash on inner (1 - 2*border_crop) region to ignore scan borders."""
    img = Image.open(image_path).convert("L")
    w, h = img.size
    box = (
        int(w * border_crop),
        int(h * border_crop),
        int(w * (1.0 - border_crop)),
        int(h * (1.0 - border_crop)),
    )
    resized = img.crop(box).resize((hash_size + 1, hash_size), Image.Resampling.LANCZOS)
    arr = np.asarray(resized, dtype=np.float32)
    return (arr[:, 1:] > arr[:, :-1]).flatten()


def dhash_hamming(h1: np.ndarray, h2: np.ndarray) -> int:
    """Return exact bit-level Hamming distance between two dHash arrays."""
    if h1.shape != h2.shape:
        raise ValueError("dHash shape mismatch")
    return int(np.sum(h1 != h2))


def inspect_scan_medium_metrics(image_path: Path | str) -> Dict[str, object]:
    """Compute physical luminance metrics distinguishing stone ink-rubbings (白字黑底拓本)."""
    img = Image.open(image_path).convert("L")
    w, h = img.size
    arr = np.asarray(img, dtype=np.float32)
    inner = arr[int(h * 0.10) : int(h * 0.90), int(w * 0.10) : int(w * 0.90)]
    dark_pixel_ratio = float(np.mean(inner < 95.0))
    bright_pixel_ratio = float(np.mean(inner > 180.0))
    is_stone_rubbing = dark_pixel_ratio > 0.42 and bright_pixel_ratio > 0.05
    return {
        "width": w,
        "height": h,
        "inner_dark_ratio": round(dark_pixel_ratio, 4),
        "inner_bright_ratio": round(bright_pixel_ratio, 4),
        "predicted_medium_signal": "STONE_INK_RUBBING_TUOBEN" if is_stone_rubbing else "LIGHT_GROUND_PAPER_LEAF",
    }
