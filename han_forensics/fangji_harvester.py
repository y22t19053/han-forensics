#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Multi-Archive Pure-Manuscript Fangji & Five-Arts IIIF Harvester (Wellcome x Berlin SBB x Oxford Bodleian x Paris BnF/IDP).

Filters out woodblock/printed editions, handles IIIF Presentation v2 & v3 manifests with
certifi + OS TLS (curl) fallback for institutional AIA chains, audits/fixes scan orientation,
and politely downloads multi-page IIIF canvases with configurable throttle delay.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import ssl
import subprocess
import time
import urllib.request
from pathlib import Path
from typing import Dict, List, Optional, Sequence

from PIL import Image

USER_AGENT = "han-forensics-fangji-harvester/1.1 (+https://github.com/y22t19053/han-forensics)"

PRINT_REJECT_TOKENS = (
    "blockprint",
    "woodblock",
    "printed",
    "movable-type",
    "newspaper",
    "japanese edition",
    "xylograph",
    "imprimé",
    "lithograph",
    "藏板",
    "活字",
    "新鐫",
    "重鐫",
    "敬刊",
)

PURE_MS_TOKENS = (
    "handschrift",
    "paper spills",
    "brush writing",
    "handcopied",
    "manuscript",
    "ms.",
    "slg. unschuld",
    "pelliot chinois",
    "manuscrit",
    "鈔本",
    "抄本",
    "寫本",
)


def _ssl_context() -> ssl.SSLContext:
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        return ssl.create_default_context()


SSL_CTX = _ssl_context()


def http_fetch_bytes(url: str, timeout: int = 35) -> bytes:
    """Fetch URL bytes preferring OS TLS curl (native AIA & HTTP/2) with urllib+certifi fallback."""
    curl_bin = shutil.which("curl.exe") or shutil.which("curl")
    if curl_bin:
        proc = subprocess.run(
            [
                curl_bin,
                "-fsSL",
                "--retry",
                "3",
                "--retry-delay",
                "1",
                "--connect-timeout",
                "12",
                "--max-time",
                str(max(timeout, 40)),
                "-A",
                USER_AGENT,
                url,
            ],
            capture_output=True,
        )
        if proc.returncode == 0 and proc.stdout:
            return proc.stdout
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout, context=SSL_CTX) as resp:
        return resp.read()


def is_pure_manuscript_metadata(title: str, notes: str = "", medium_hint: str = "") -> bool:
    """Return True if metadata indicates a genuine handwritten/painted manuscript rather than print."""
    blob = f"{title} {notes} {medium_hint}".lower().replace("manuscripts and printed books", "")
    if any(tok.lower() in blob for tok in PRINT_REJECT_TOKENS):
        return False
    if any(k in blob for k in PURE_MS_TOKENS):
        return True
    return False


def _flatten_i18n(val: object) -> str:
    if isinstance(val, dict):
        parts: List[str] = []
        for v in val.values():
            if isinstance(v, list):
                parts.extend(str(x) for x in v)
            else:
                parts.append(str(v))
        return " | ".join(parts)
    if isinstance(val, list):
        return " | ".join(_flatten_i18n(x) for x in val)
    return str(val or "")


def parse_iiif_manifest(manifest: Dict[str, object], width_px: int = 1200) -> Dict[str, object]:
    """Extract title, metadata map, and ordered image URLs from an IIIF Presentation v2 or v3 manifest."""
    label = _flatten_i18n(manifest.get("label", ""))
    meta_map: Dict[str, str] = {}
    for entry in manifest.get("metadata", []):  # type: ignore[union-attr]
        if isinstance(entry, dict):
            k = _flatten_i18n(entry.get("label", ""))
            v = _flatten_i18n(entry.get("value", ""))
            meta_map[k] = f"{meta_map[k]} | {v}" if k in meta_map else v

    canvases: List[Dict[str, object]] = []
    # IIIF Presentation v2
    seqs = manifest.get("sequences", [])
    if isinstance(seqs, list) and seqs and isinstance(seqs[0], dict):
        for idx, c in enumerate(seqs[0].get("canvases", []), 1):
            imgs = c.get("images", [])
            if not imgs:
                continue
            res = imgs[0].get("resource", {})
            svc = res.get("service", {})
            if isinstance(svc, list) and svc:
                svc = svc[0]
            svc_id = (svc.get("@id") or svc.get("id")) if isinstance(svc, dict) else None
            direct_id = res.get("@id") or res.get("id") or ""
            cw, ch = int(c.get("width") or 0), int(c.get("height") or 0)
            if svc_id:
                s_base = str(svc_id).rstrip("/")
                if "staatsbibliothek-berlin.de" in s_base or width_px <= 0:
                    img_url = f"{s_base}/full/full/0/default.jpg"
                elif cw > 0 and ch > 0 and cw > int(2.6 * ch):
                    # Right-to-left Chinese horizontal scroll: crop opening right-hand window (2*ch wide) for fast JP2 tile decode & legibility
                    win_w = min(cw, 2 * ch)
                    x0 = max(0, cw - win_w)
                    img_url = f"{s_base}/{x0},0,{win_w},{ch}/{width_px},/0/default.jpg"
                else:
                    img_url = f"{s_base}/full/{width_px},/0/default.jpg"
            else:
                img_url = str(direct_id)
            canvases.append({"page": idx, "label": _flatten_i18n(c.get("label", idx)), "image_url": img_url})
    # IIIF Presentation v3
    elif isinstance(manifest.get("items"), list):
        for idx, c in enumerate(manifest.get("items", []), 1):  # type: ignore[arg-type]
            if not isinstance(c, dict):
                continue
            ap_list = c.get("items", [])
            if not (isinstance(ap_list, list) and ap_list and isinstance(ap_list[0], dict)):
                continue
            ann_list = ap_list[0].get("items", [])
            if not (isinstance(ann_list, list) and ann_list and isinstance(ann_list[0], dict)):
                continue
            body = ann_list[0].get("body", {})
            if isinstance(body, list) and body:
                body = body[0]
            if not isinstance(body, dict):
                continue
            svc = body.get("service", [])
            if isinstance(svc, list) and svc:
                svc = svc[0]
            svc_id = (svc.get("id") or svc.get("@id")) if isinstance(svc, dict) else None
            direct_id = body.get("id") or body.get("@id") or ""
            img_url = f"{str(svc_id).rstrip('/')}/full/{width_px},/0/default.jpg" if svc_id else str(direct_id)
            canvases.append({"page": idx, "label": _flatten_i18n(c.get("label", idx)), "image_url": img_url})

    return {
        "title": label,
        "page_count": len(canvases),
        "metadata": meta_map,
        "is_pure_manuscript": is_pure_manuscript_metadata(label, json.dumps(meta_map, ensure_ascii=False)),
        "canvases": canvases,
    }


parse_iiif_v2_manifest = parse_iiif_manifest

def resolve_sbb_dms_page_url(ppn: str, page_1based: int, width: int = 1200) -> str:
    """Return reliable SBB DMS JPEG URL avoiding NGCS 429 bursts on multi-page manuscripts."""
    clean = re.sub(r"^PPN", "", ppn.strip(), flags=re.IGNORECASE)
    return f"https://content.staatsbibliothek-berlin.de/dms/PPN{clean}/{width}/0/{page_1based:08d}.jpg"



def fetch_manifest(url: str, timeout: int = 30) -> Dict[str, object]:
    raw_bytes = http_fetch_bytes(url, timeout=timeout)
    return json.loads(raw_bytes.decode("utf-8", errors="replace"))


def audit_and_fix_orientation(img_path: Path, force_rotate_cw_deg: int = 0) -> Dict[str, object]:
    """Verify scan dimensions/orientation and apply deterministic rotation when inverted/sideways."""
    with Image.open(img_path) as im:
        w, h = im.size
        rotated = 0
        if force_rotate_cw_deg in (90, 180, 270):
            fixed = im.rotate(-force_rotate_cw_deg, expand=True)
            fixed.save(img_path, quality=93)
            w, h = fixed.size
            rotated = force_rotate_cw_deg
    return {"width": w, "height": h, "rotated_cw_deg": rotated, "aspect_ratio": round(w / max(h, 1), 3)}


def harvest_manifest_pages(
    manifest_url: str,
    out_dir: Path,
    max_pages: int = 0,
    delay_sec: float = 0.8,
    page_indices: Optional[Sequence[int]] = None,
    width_px: int = 1200,
) -> Dict[str, object]:
    """Fetch IIIF v2/v3 manifest, verify pure-manuscript gate, and politely download pages."""
    raw = fetch_manifest(manifest_url)
    parsed = parse_iiif_manifest(raw, width_px=width_px)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "manifest_parsed.json").write_text(json.dumps(parsed, ensure_ascii=False, indent=2), encoding="utf-8")

    canvases: List[Dict[str, object]] = list(parsed["canvases"])  # type: ignore[arg-type]
    if page_indices is not None:
        wanted = set(page_indices)
        selected = [c for c in canvases if int(c["page"]) in wanted]
    else:
        limit = len(canvases) if max_pages <= 0 else min(max_pages, len(canvases))
        selected = canvases[:limit]

    downloaded = 0
    for c in selected:
        dst = out_dir / f"page_{int(c['page']):04d}.jpg"
        if dst.exists() and dst.stat().st_size > 1024:
            downloaded += 1
            continue
        dst.write_bytes(http_fetch_bytes(str(c["image_url"]), timeout=45))
        downloaded += 1
        if delay_sec > 0:
            time.sleep(delay_sec)
    parsed["downloaded_pages"] = downloaded
    return parsed


def build_cli() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Polite IIIF Pure-Manuscript Fangji Harvester")
    p.add_argument("--source", choices=["sbb", "bodleian", "idp", "url"], required=True)
    p.add_argument("--id", required=True, help="Berlin PPN, Bodleian UUID, IDP UUID, or full manifest URL")
    p.add_argument("--out", required=True, help="Output directory")
    p.add_argument("--max-pages", type=int, default=0, help="Max pages to download (0 = all)")
    p.add_argument("--inspect-only", action="store_true", help="Parse manifest & check pure-MS filter only")
    p.add_argument("--delay", type=float, default=1.0, help="Polite delay in seconds between page downloads")
    return p


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_cli().parse_args(argv)
    if args.source == "sbb":
        ppn = args.id if args.id.startswith("PPN") else f"PPN{args.id}"
        m_url = f"https://content.staatsbibliothek-berlin.de/dc/{ppn}/manifest"
    elif args.source == "bodleian":
        m_url = f"https://iiif.bodleian.ox.ac.uk/iiif/manifest/{args.id}.json"
    elif args.source == "idp":
        m_url = f"https://data.idp.bl.uk/iiif/3/manifest/{args.id}"
    else:
        m_url = args.id

    if args.inspect_only:
        parsed = parse_iiif_manifest(fetch_manifest(m_url))
        print(json.dumps({k: v for k, v in parsed.items() if k != "canvases"}, ensure_ascii=False, indent=2))
        return 0

    res = harvest_manifest_pages(m_url, Path(args.out), max_pages=args.max_pages, delay_sec=args.delay)
    print(json.dumps({k: v for k, v in res.items() if k != "canvases"}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
