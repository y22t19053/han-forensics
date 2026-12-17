# SPDX-License-Identifier: AGPL-3.0-only
"""Command-line entrypoint for han-forensics (AGPL-3.0-only)."""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from pathlib import Path
from typing import Optional, Sequence

from han_forensics.chronology_sat import audit_guangyun_fanqie_hypergraph, solve_chronology_bounds
from han_forensics.codicology import (
    compute_inner_dhash,
    dhash_hamming,
    inspect_scan_medium_metrics,
    triage_wellcome_manifest,
)
from han_forensics.cpsat_guangyun import (
    build_guangyun_char_rime_map,
    permutation_rhyme_coherence_test,
    solve_guangyun_initial_min_cut,
)
from han_forensics.entropy_anatomy import analyze_prose_entropy
from han_forensics.fangji_wushu import (
    audit_catalog_romanization_traps,
    classify_fangji_wushu_text,
    verify_acupuncture_terminology,
)
from han_forensics.surprisal_gpu import LocalCausalSurprisalScanner, run_anonymized_surprisal_benchmark


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="han-forensics",
        description="Computational codicology, Guangyun fanqie hypergraph court & prose entropy CLI",
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    p_w = sub.add_parser("triage-wellcome", help="Triage Wellcome undated Chinese manuscript JSON")
    p_w.add_argument("--manifest", required=True, help="Path to Wellcome JSON records")

    p_d = sub.add_parser("compare-scans", help="Check duplicate physical leaf across two IIIF scans")
    p_d.add_argument("img_a")
    p_d.add_argument("img_b")

    p_m = sub.add_parser("inspect-scan", help="Inspect physical medium luminance (rubbing vs paper)")
    p_m.add_argument("image")

    p_g = sub.add_parser("audit-guangyun", help="Audit Guangyun 3,874-xiaoyun fanqie polyphonic hypergraph")
    p_g.add_argument("--sieux-yonh", required=True)
    p_g.add_argument("--dzih", required=True)

    p_k = sub.add_parser(
        "solve-guangyun-cuts",
        help="Solve exact minimum polyphonic/leige edge cut via OR-Tools CP-SAT (graceful fallback)",
    )
    p_k.add_argument("--sieux-yonh", required=True)
    p_k.add_argument("--dzih", required=True)
    p_k.add_argument("--workers", type=int, default=None)

    p_r = sub.add_parser(
        "test-rhyme-pvalue",
        help="Run 10^5-permutation Monte Carlo rhyme-coherence significance test on semicolon-separated stanzas",
    )
    p_r.add_argument("--sieux-yonh", required=True)
    p_r.add_argument("--dzih", required=True)
    p_r.add_argument("--stanzas", required=True, help="Semicolon-separated stanza end-chars, e.g. '東同空;支知奇'")
    p_r.add_argument("--permutations", type=int, default=100_000)

    p_c = sub.add_parser("solve-date", help="Compute [TPQ, TAQ] chronology interval")
    p_c.add_argument("--cite", action="append", default=[], help="Cited work title")
    p_c.add_argument("--reign", help="Reign title, e.g. 道光")
    p_c.add_argument("--year", type=int, help="Reign year integer, e.g. 23")
    p_c.add_argument("--jiazi", help="Optional stated sexagenary pair, e.g. 癸卯")
    p_c.add_argument("--avoid-taboo", action="append", default=[], help="Avoided Qing taboo character")
    p_c.add_argument("--unavoided-taboo", action="append", default=[], help="Preserved un-tabooed character")

    p_e = sub.add_parser("scan-entropy", help="Run 6-invariant boilerplate entropy scan on UTF-8 text")
    p_e.add_argument("text_file")

    p_s = sub.add_parser("scan-surprisal", help="Run local causal-LM token-surprisal variance & burstiness scan")
    p_s.add_argument("text_file")
    p_s.add_argument("--model", default="gpt2-medium")
    p_s.add_argument("--fallback-only", action="store_true")

    p_b = sub.add_parser("benchmark-surprisal", help="Run anonymized public-domain vs synthetic boilerplate benchmark")
    p_b.add_argument("--model", default="gpt2-medium")
    p_b.add_argument("--fallback-only", action="store_true")

    p_f = sub.add_parser("scan-wushu", help="Run Five-Arts (山·医·命·相·卜) & TCM materia medica / acupoint forensics")
    p_f.add_argument("--text", default="", help="Direct UTF-8 classical Chinese snippet")
    p_f.add_argument("--file", help="Optional path to UTF-8 text file")
    p_f.add_argument("--catalog-title", default="", help="Optional legacy Western catalog title to check for traps")
    return p


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    if args.cmd == "triage-wellcome":
        recs = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
        _, summary = triage_wellcome_manifest(recs)
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "compare-scans":
        ha = compute_inner_dhash(args.img_a)
        hb = compute_inner_dhash(args.img_b)
        dist = dhash_hamming(ha, hb)
        print(json.dumps({"hamming_bits_of_256": dist, "same_physical_leaf": dist < 64}, indent=2))
        return 0
    if args.cmd == "inspect-scan":
        print(json.dumps(inspect_scan_medium_metrics(args.image), indent=2))
        return 0
    if args.cmd == "audit-guangyun":
        res = audit_guangyun_fanqie_hypergraph(args.sieux_yonh, args.dzih)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "solve-guangyun-cuts":
        cut_res = solve_guangyun_initial_min_cut(args.sieux_yonh, args.dzih, max_workers=args.workers)
        print(json.dumps(asdict(cut_res), ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "test-rhyme-pvalue":
        rmap = build_guangyun_char_rime_map(args.sieux_yonh, args.dzih)
        stanzas = [list(seg.strip()) for seg in args.stanzas.split(";") if len(seg.strip()) >= 2]
        pv = permutation_rhyme_coherence_test(stanzas, rmap, n_permutations=args.permutations)
        print(json.dumps(pv, ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "solve-date":
        colophons = [(args.reign, args.year, args.jiazi)] if (args.reign and args.year) else []
        verdict = solve_chronology_bounds(
            cited_titles=args.cite,
            colophon_reign_dates=colophons,
            avoided_taboo_chars=args.avoid_taboo,
            unavoided_taboo_chars_strict=args.unavoided_taboo,
        )
        print(json.dumps(asdict(verdict), ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "scan-entropy":
        txt = Path(args.text_file).read_text(encoding="utf-8")
        print(json.dumps(asdict(analyze_prose_entropy(txt)), ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "scan-surprisal":
        txt = Path(args.text_file).read_text(encoding="utf-8")
        scanner = LocalCausalSurprisalScanner(model_name=args.model, force_fallback=args.fallback_only)
        print(json.dumps(asdict(scanner.scan_text(txt)), ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "benchmark-surprisal":
        res = run_anonymized_surprisal_benchmark(model_name=args.model, force_fallback=args.fallback_only)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "scan-wushu":
        txt = args.text or (Path(args.file).read_text(encoding="utf-8") if args.file else "")
        rep = asdict(classify_fangji_wushu_text(txt))
        rep["acupuncture_audit"] = verify_acupuncture_terminology(txt)
        rep["catalog_traps"] = audit_catalog_romanization_traps(args.catalog_title)
        print(json.dumps(rep, ensure_ascii=False, indent=2))
        return 0
    return 1
