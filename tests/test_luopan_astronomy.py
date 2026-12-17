#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Unit tests for Blade 5: 28-Lunar-Mansion Equatorial Precession & Luopan Forensics."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from han_forensics.luopan_astronomy import (
    HISTORICAL_CANONS,
    audit_luopan_mansions,
    compute_mansion_widths_at_year,
    parse_chinese_du,
)

# Verbatim 28-Lunar-Mansion rim inscriptions visually transcribed from Wellcome Museum No A642257 (L0045144)
WELLCOME_A642257_RIM = (
    "角十二度太", "亢九度半", "氐十六度少", "房五度半", "心六度少", "尾十八度", "箕九度半",
    "斗二十三度太", "牛七度", "女十一度", "虛九度", "危十六度", "室十八度少", "壁九度太",
    "奎十八度", "婁十二度太", "胃十五度少", "昴十一度", "畢十六度半", "觜半", "參九度半",
    "井三十度少", "鬼二", "柳十三度半", "星六太", "張十七度太", "翼二十度少", "軫十八度太",
)


class TestLuopanAstronomy(unittest.TestCase):
    def test_historical_canons_sum_to_365_25(self) -> None:
        for name, cmap in HISTORICAL_CANONS.items():
            self.assertEqual(len(cmap), 28, msg=name)
            self.assertAlmostEqual(sum(cmap.values()), 365.25, delta=0.01, msg=name)

    def test_wellcome_a642257_exact_365_25_closure(self) -> None:
        parsed = {s[0]: parse_chinese_du(s) for s in WELLCOME_A642257_RIM}
        self.assertEqual(len(parsed), 28)
        self.assertAlmostEqual(sum(parsed.values()), 365.25, places=6)
        audit = audit_luopan_mansions(
            parsed,
            ring_features=("先天八卦", "八煞黃泉", "二十四天星", "天帝", "穿山七十二龍", "中針", "縫針"),
            zui_before_shen=True,
        )
        self.assertEqual(audit.total_du, 365.25)
        self.assertEqual(audit.zui_du, 0.5)
        self.assertEqual(audit.shen_du, 9.5)
        self.assertEqual(audit.closest_historical_canon, "Ming_Qing_Sanhe_Luojing_365d25")
        self.assertAlmostEqual(audit.canon_l1_distance_du, 0.0, places=6)
        self.assertIn("徽盤三合賴公催官天星羅經", audit.school_classification)

    def test_zui_shen_precession_zero_crossing(self) -> None:
        w_1150 = compute_mansion_widths_at_year(1150, preserve_traditional_order=True)
        w_1300 = compute_mansion_widths_at_year(1300, preserve_traditional_order=True)
        self.assertGreater(w_1150["觜"], 0.0)
        self.assertLess(w_1300["觜"], 0.0)
        crossing = next(y for y in range(1150, 1300) if compute_mansion_widths_at_year(y)["觜"] <= 0.0)
        self.assertEqual(crossing, 1202)


if __name__ == "__main__":
    unittest.main()
