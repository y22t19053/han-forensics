# SPDX-License-Identifier: AGPL-3.0-only
"""Automated Clean-Room Verification Suite for han-forensics v1.0.0."""

from __future__ import annotations

import csv
import json
import os
import unittest
from pathlib import Path

from PIL import Image

from han_forensics.chronology_sat import (
    audit_guangyun_fanqie_hypergraph,
    solve_chronology_bounds,
    verify_reign_jiazi_colophon,
)
from han_forensics.codicology import (
    canonicalize_wellcome_shelfmark,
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
from han_forensics.surprisal_gpu import run_anonymized_surprisal_benchmark


REPO_ROOT = Path(__file__).resolve().parent.parent
LIVE_DATA_DIR = Path(os.environ.get("HAN_FORENSICS_TEST_DATA", ""))


class TestHanForensics(unittest.TestCase):
    def test_shelfmark_cross_work_canonicalization(self) -> None:
        self.assertEqual(canonicalize_wellcome_shelfmark(["L0050538", "Or 53"], "uub68psp")[1], "OR_CHINESE_53")
        self.assertEqual(canonicalize_wellcome_shelfmark(["L0020660", "Or (Chinese) 53"], "z2t9kdyg")[1], "OR_CHINESE_53")
        self.assertEqual(canonicalize_wellcome_shelfmark(["L0050531", "Or 45"], "pwbhcjyn")[1], "OR_CHINESE_45")
        self.assertEqual(canonicalize_wellcome_shelfmark(["L0020837", "Or Chinese, 45(i)"], "ubegcvkc")[1], "OR_CHINESE_45")
        self.assertEqual(canonicalize_wellcome_shelfmark(["L0050516", "Or 10"], "cbfssnzc")[1], "OR_CHINESE_10")
        self.assertEqual(canonicalize_wellcome_shelfmark(["L0050612", "Or 10i"], "wnmd53j7")[1], "OR_CHINESE_10")

    def test_chronology_jiazi_and_tpq_taq_bounds(self) -> None:
        c1843 = verify_reign_jiazi_colophon("道光", 23, "癸卯")
        self.assertEqual(c1843["gregorian_year"], 1843)
        self.assertTrue(c1843["jiazi_congruent"])

        bad = verify_reign_jiazi_colophon("道光", 23, "甲辰")
        self.assertFalse(bad["jiazi_congruent"])

        v_or14 = solve_chronology_bounds(cited_titles=["萬病回春", "魯府禁方"], avoided_taboo_chars=["玄"])
        self.assertTrue(v_or14.consistent)
        self.assertEqual(v_or14.tpq, 1662)

        # Wellcome Or Chinese MS 99 (L0050712): 雍正七年 (1729) + Daoguang taboo 威寕 (U+5BD5 avoiding 旻寧, >=1821) + Qing 國朝 (<=1911)
        v_ms99 = solve_chronology_bounds(
            colophon_reign_dates=[("雍正", 7, None)],
            avoided_taboo_chars=["寧"],
            explicit_taq=1911,
        )
        self.assertTrue(v_ms99.consistent)
        self.assertEqual((v_ms99.tpq, v_ms99.taq), (1821, 1911))

    def test_prose_entropy_and_surprisal_fallback_benchmark(self) -> None:
        natural = (
            "四明張君世賢，字天成者，圖註難經，予既為作叙矣。呂公併取其圖註脉訣，梓而行之。"
            "余閱醫鑑、回春、仙方、神彀、魯府禁方諸書，不覺憮然嘆曰：非有天資極高者，曷能窺其藩哉！"
            "截瘧用常山、草果、檳榔、柴胡；補氣用潞參、雲苓、白朮、炙草，生薑為引。"
        )
        boilerplate = (
            "在當代文學研究的背景下，值得注意的是，我們不僅要進行話語體系的構建，而且要實現審美維度的賦能。"
            "一方面，作為敘事場域的底層邏輯而言，需要進行範式轉型的抓手；另一方面，總而言之，通過頂層設計的閉環耦合，"
            "顯而易見能夠在生態位的背景下進行多維度的賦能與話語體系的重構。"
        )
        p_nat = analyze_prose_entropy(natural)
        p_boi = analyze_prose_entropy(boilerplate)
        self.assertLess(p_nat.boilerplate_collapse_index, 15.0)
        self.assertGreater(p_boi.boilerplate_collapse_index, 45.0)
        self.assertGreater(p_nat.mattr_50, p_boi.mattr_50)

        bench = run_anonymized_surprisal_benchmark(force_fallback=True)
        g_cls = bench["groups"]["public_domain_classical_prose"]
        g_boi = bench["groups"]["synthetic_bureaucratic_boilerplate"]
        self.assertLess(g_cls["mean_boilerplate_collapse_index"], 15.0)
        self.assertGreater(g_boi["mean_boilerplate_collapse_index"], 45.0)

    def test_permutation_rhyme_coherence_100k_pvalue(self) -> None:
        toy_rimes = {
            "東": {"東"}, "同": {"東"}, "空": {"東"}, "風": {"東"},
            "支": {"支"}, "知": {"支"}, "奇": {"支"}, "離": {"支"},
            "陽": {"陽"}, "光": {"陽"}, "霜": {"陽"}, "鄉": {"陽"},
            "先": {"先"}, "天": {"先"}, "年": {"先"}, "眠": {"先"},
        }
        stanzas = [["東", "同", "空", "風"], ["支", "知", "奇", "離"], ["陽", "光", "霜", "鄉"], ["先", "天", "年", "眠"]]
        res = permutation_rhyme_coherence_test(stanzas, toy_rimes, n_permutations=100_000, seed=42)
        self.assertEqual(res["observed_rhyming_pairs"], 24)
        self.assertLess(res["p_value"], 1e-4)

    def test_wellcome_83_reconciliation_tsv_100pct_verified(self) -> None:
        tsv_p = REPO_ROOT / "benchmarks" / "wellcome_83" / "wellcome_83_reconciliation_v1.tsv"
        with tsv_p.open("r", encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh, delimiter="\t"))
        self.assertEqual(len(rows), 83)
        self.assertEqual(len({r["canonical_physical_id"] for r in rows}), 60)
        for r in rows:
            self.assertTrue(r["forensic_status"].startswith("VISUAL_VERIFIED_"), r["work_id"])
            self.assertNotIn("Pending", r["verified_date_or_tpq"], r["work_id"])

    def test_repository_hygiene_line_caps_zero_exif_and_markdown_rules(self) -> None:
        forbidden_tokens = (
            "/" + "working_dir" + "/",
            "11ee" + "11",
            "c:\\" + "users",
            "c:/" + "users",
            "antigrav" + "ity",
        )
        png_count = 0
        for p in REPO_ROOT.rglob("*"):
            if not p.is_file() or p.name == "LICENSE" or "__pycache__" in p.parts or ".git" in p.parts:
                continue
            if p.suffix.lower() in {".png", ".jpg", ".jpeg"}:
                png_count += 1
                im = Image.open(p)
                self.assertEqual(len(im.getexif()), 0, f"EXIF metadata leak in {p.name}")
                self.assertEqual(len(im.info), 0, f"Image ancillary chunk leak in {p.name}: {im.info}")
                continue
            txt = p.read_text(encoding="utf-8")
            lines = txt.splitlines()
            if p.suffix in {".py", ".md", ".cff", ".toml"}:
                self.assertLessEqual(len(lines), 650, f"{p.name} exceeds 650-line modularity cap")
            if p.suffix == ".md":
                for idx, ln in enumerate(lines, 1):
                    self.assertNotEqual(ln.strip(), "---", f"Horizontal rule forbidden in {p.name}:{idx}")
            low = txt.lower()
            for bad in forbidden_tokens:
                self.assertNotIn(bad, low, f"Path/environment leak '{bad}' in {p}")
        self.assertGreaterEqual(png_count, 8)

    def test_live_wellcome_and_guangyun_benchmarks_if_present(self) -> None:
        if not LIVE_DATA_DIR.is_dir():
            return
        w_json = LIVE_DATA_DIR / "wellcome_undated_chinese_mss.json"
        if w_json.exists():
            recs = json.loads(w_json.read_text(encoding="utf-8"))
            _, summary = triage_wellcome_manifest(recs)
            self.assertEqual(summary["total_catalog_records"], 83)
            self.assertEqual(summary["distinct_physical_shelfmarks"], 60)

        p_a = LIVE_DATA_DIR / "Or53_p2_L0050539.jpg"
        p_b = LIVE_DATA_DIR / "OrChinese53_L0020660.jpg"
        p_c = LIVE_DATA_DIR / "Or53_blind_p1_L0050538.jpg"
        p_rub = LIVE_DATA_DIR / "blind_fs6z4udn_L0020887.jpg"
        if p_a.exists() and p_b.exists() and p_c.exists() and p_rub.exists():
            ha, hb, hc = compute_inner_dhash(p_a), compute_inner_dhash(p_b), compute_inner_dhash(p_c)
            self.assertLess(dhash_hamming(ha, hb), 64)
            self.assertGreater(dhash_hamming(ha, hc), 96)
            rub_m = inspect_scan_medium_metrics(p_rub)
            self.assertEqual(rub_m["predicted_medium_signal"], "STONE_INK_RUBBING_TUOBEN")

        sy = LIVE_DATA_DIR / "SieuxYonh.txt"
        dz = LIVE_DATA_DIR / "Dzih.txt"
        if sy.exists() and dz.exists():
            g = audit_guangyun_fanqie_hypergraph(sy, dz)
            self.assertEqual(g["total_xiaoyun"], 3874)
            self.assertEqual(g["valid_2char_fanqie"], 3872)
            self.assertEqual(g["polyphonic_upper_speller_edges"], 168)
            self.assertEqual(g["polyphonic_lower_speller_edges"], 638)
            self.assertEqual(g["polyphonic_lower_rime_base_edges"], 280)

            mc_sat = solve_guangyun_initial_min_cut(sy, dz, force_fallback=False)
            mc_fb = solve_guangyun_initial_min_cut(sy, dz, force_fallback=True)
            self.assertEqual(mc_sat.solver_status, "OPTIMAL")
            self.assertEqual(mc_sat.post_cut_contaminated_components, 0)
            self.assertEqual(mc_sat.optimal_min_cut_edges, mc_fb.optimal_min_cut_edges)

            rmap = build_guangyun_char_rime_map(sy, dz)
            pv = permutation_rhyme_coherence_test(
                [["東", "同", "空"], ["支", "知", "奇"], ["陽", "光", "霜"], ["先", "天", "年"]],
                rmap,
                n_permutations=100_000,
                seed=7,
            )
            self.assertLess(pv["p_value"], 1e-3)


    def test_blade4_fangji_wushu_five_arts_and_traps(self) -> None:
        jinhua = "金花廟 金花將軍仙方第十三：紅棉花一聽，用之一錢，照方服益，賈詠笙敬刊"
        rep = classify_fangji_wushu_text(jinhua)
        self.assertEqual(rep.arts_detected, ("医", "卜"))
        self.assertTrue(rep.is_cross_art_hybrid)
        self.assertIn("賈詠笙敬刊", rep.woodblock_imprint_hits)
        self.assertIn("粵東", rep.inferred_region or "")

        spleen_blob = (
            "足太陰脾經左右四十二穴：隱白、大都、太白、公孫、商丘、三陰交、漏谷、"
            "地机、陰陵泉、血海、箕門、衝門、府舍、腹結、大橫、腹哀、食竇、天谿、胷鄉、周荣、大包；"
            "九針圖：鑱針、圓針、鍉針、鋒針"
        )
        ac = verify_acupuncture_terminology(spleen_blob)
        self.assertTrue(ac["spleen_meridian_complete_21"])
        self.assertEqual(ac["nine_needles_count"], 4)

        traps = audit_catalog_romanization_traps("Chinese manuscript Yu-t'ien Wang Ch'ing-jen chu.", "丸毒散膽熊")
        self.assertEqual(len(traps), 2)

        tsv_p = REPO_ROOT / "benchmarks" / "wellcome_83" / "wellcome_83_reconciliation_v1.tsv"
        with tsv_p.open("r", encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh, delimiter="\t"))
        self.assertEqual(sum(1 for r in rows if r["five_arts_domain"].startswith("WUSHU_")), 49)

if __name__ == "__main__":
    unittest.main()
