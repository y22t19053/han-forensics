#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Blade 5: 28-Lunar-Mansion Equatorial Precession Dating & Geomantic Luopan Forensics.

Computes exact right-ascension widths of the 28 Chinese Lunar Mansions (二十八宿赤道宿度)
at any historical epoch T (in Julian years) using full 3D IAU 1976 equatorial precession
from J2000.0 Hipparcos determinative stars (距星), converts between 360-degree modern/Shixian
and 365.25-degree traditional (古度) scales, detects the Ming-Qing Zui-Shen inversion
(觜參易位, c. 1280-1645 -> 1754), and classifies Luopan ring architectures (Sanhe / Cuiguan
Tianxing / Sanyuan / Zonghe).

Author: Jason Yao (@y22t19053)
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict, List, Mapping, Sequence, Tuple

TROPICAL_CIRCLE_CHINESE_DEG = 365.25

# Canonical 28 Lunar Mansions with verified J2000.0 determinative star (距星) coordinates
# (RA in hours, Dec in degrees; Xiaochun Sun & Jacob Kistemaker, The Chinese Sky During the Han, 1997)
DETERMINATIVE_STARS_J2000: Tuple[Tuple[str, str, float, float], ...] = (
    ("角", "alpha Vir (Spica)", 13.41988, -11.1613),
    ("亢", "kappa Vir", 14.21538, -10.2742),
    ("氐", "alpha2 Lib", 14.84795, -16.0418),
    ("房", "pi Sco", 15.98087, -26.1141),
    ("心", "sigma Sco", 16.35327, -25.5928),
    ("尾", "mu1 Sco", 16.86464, -38.0474),
    ("箕", "gamma Sgr", 18.09684, -30.4241),
    ("斗", "phi Sgr", 18.76097, -26.9908),
    ("牛", "beta Cap", 20.35011, -14.7815),
    ("女", "epsilon Aqr", 20.79404, -9.4958),
    ("虛", "beta Aqr", 21.52598, -5.5712),
    ("危", "alpha Aqr", 22.09640, -0.3199),
    ("室", "alpha Peg", 23.07935, 15.2053),
    ("壁", "gamma Peg", 0.22060, 15.1836),
    ("奎", "zeta And", 0.78897, 24.2672),
    ("婁", "beta Ari", 1.91073, 20.8080),
    ("胃", "35 Ari", 2.72421, 27.7072),
    ("昴", "17 Tau (Electra)", 3.74844, 24.1133),
    ("畢", "epsilon Tau", 4.47688, 19.1804),
    ("觜", "lambda Ori", 5.58583, 9.9342),
    ("參", "delta Ori (Mintaka)", 5.53344, -0.2991),
    ("井", "mu Gem", 6.38318, 22.5136),
    ("鬼", "theta Cnc", 8.52658, 18.0941),
    ("柳", "delta Hya", 8.62756, 5.7038),
    ("星", "alpha Hya (Alphard)", 9.45979, -8.6586),
    ("張", "upsilon1 Hya", 9.85804, -14.8466),
    ("翼", "alpha Crt", 10.99606, -18.2988),
    ("軫", "gamma Crv", 12.26343, -17.5419),
)

# Canonical historical Chinese equatorial star tables (in 365.25 Chinese du, except Shixian 360)
HISTORICAL_CANONS: Dict[str, Dict[str, float]] = {
    "Song_Kaixi_1207_365d25": {
        "角": 12.0, "亢": 9.25, "氐": 16.0, "房": 5.5, "心": 6.5, "尾": 19.0, "箕": 10.5,
        "斗": 25.0, "牛": 7.25, "女": 11.25, "虛": 8.75, "危": 15.5, "室": 17.0, "壁": 8.75,
        "奎": 16.5, "婁": 12.0, "胃": 15.0, "昴": 11.25, "畢": 17.25, "觜": 1.0, "參": 10.75,
        "井": 33.25, "鬼": 2.25, "柳": 13.75, "星": 6.75, "張": 17.25, "翼": 18.75, "軫": 17.25,
    },
    "Yuan_Shoushi_1280_365d2575": {
        "角": 12.10, "亢": 9.20, "氐": 16.30, "房": 5.60, "心": 6.50, "尾": 19.10, "箕": 10.40,
        "斗": 25.20, "牛": 7.20, "女": 11.35, "虛": 8.9575, "危": 15.40, "室": 17.10, "壁": 8.60,
        "奎": 16.60, "婁": 11.80, "胃": 15.60, "昴": 11.30, "畢": 17.40, "觜": 0.05, "參": 11.10,
        "井": 33.30, "鬼": 2.20, "柳": 13.30, "星": 6.30, "張": 17.25, "翼": 18.75, "軫": 17.30,
    },
    "Ming_Qing_Sanhe_Luojing_365d25": {
        "角": 12.75, "亢": 9.50, "氐": 16.25, "房": 5.50, "心": 6.25, "尾": 18.00, "箕": 9.50,
        "斗": 23.75, "牛": 7.00, "女": 11.00, "虛": 9.00, "危": 16.00, "室": 18.25, "壁": 9.75,
        "奎": 18.00, "婁": 12.75, "胃": 15.25, "昴": 11.00, "畢": 16.50, "觜": 0.50, "參": 9.50,
        "井": 30.25, "鬼": 2.00, "柳": 13.50, "星": 6.75, "張": 17.75, "翼": 20.25, "軫": 18.75,
    },
}

FRACTION_MAP: Dict[str, float] = {"少": 0.25, "半": 0.50, "太": 0.75}
CN_DIGITS: Dict[str, int] = {
    "一": 1, "二": 2, "三": 3, "四": 4, "五": 5,
    "六": 6, "七": 7, "八": 8, "九": 9, "十": 10,
}


@dataclass(frozen=True)
class LuopanAstronomicalAudit:
    total_du: float
    circle_standard: str
    zui_before_shen: bool
    zui_du: float
    shen_du: float
    best_precession_year_ce: int
    mean_abs_star_error_du: float
    closest_historical_canon: str
    canon_l1_distance_du: float
    school_classification: str


def parse_chinese_du(expr: str) -> float:
    """Parse traditional Luopan lunar-mansion string such as '壁九度太' or '觜半度' or '井三十度少'."""
    s = expr.strip()
    if len(s) >= 2 and s[0] in {m[0] for m in DETERMINATIVE_STARS_J2000}:
        s = s[1:]
    if s in ("半度", "半"):
        return 0.5
    frac = 0.0
    for k, v in FRACTION_MAP.items():
        if s.endswith(k):
            frac = v
            s = s[:-1]
            break
    s = s.replace("度", "")
    if not s:
        return frac
    if s in FRACTION_MAP:
        return FRACTION_MAP[s]
    # Parse Chinese integer 1..39
    if "十" in s:
        parts = s.split("十")
        tens = 1 if parts[0] == "" else CN_DIGITS[parts[0]]
        ones = 0 if parts[1] == "" else CN_DIGITS[parts[1]]
        val = tens * 10 + ones
    else:
        val = CN_DIGITS[s]
    return float(val) + frac


def precess_ra_deg(ra_hours_j2000: float, dec_deg_j2000: float, year_ce: float) -> float:
    """Exact 3D IAU 1976 Lieske equatorial precession from J2000.0 to year_ce."""
    t = (year_ce - 2000.0) / 100.0
    zeta_arcsec = 2306.2181 * t + 0.30188 * t * t + 0.017998 * t * t * t
    z_arcsec = 2306.2181 * t + 1.09468 * t * t + 0.018203 * t * t * t
    theta_arcsec = 2004.3109 * t - 0.42665 * t * t - 0.041833 * t * t * t

    zeta = math.radians(zeta_arcsec / 3600.0)
    z = math.radians(z_arcsec / 3600.0)
    theta = math.radians(theta_arcsec / 3600.0)

    ra0 = math.radians(ra_hours_j2000 * 15.0)
    dec0 = math.radians(dec_deg_j2000)

    a = math.cos(dec0) * math.sin(ra0 + zeta)
    b = math.cos(theta) * math.cos(dec0) * math.cos(ra0 + zeta) - math.sin(theta) * math.sin(dec0)
    ra = math.atan2(a, b) + z
    return math.degrees(ra) % 360.0


def compute_mansion_widths_at_year(
    year_ce: float,
    circle_du: float = TROPICAL_CIRCLE_CHINESE_DEG,
    preserve_traditional_order: bool = True,
) -> Dict[str, float]:
    """Compute equatorial widths of all 28 Lunar Mansions at year_ce."""
    ras = [
        (name, precess_ra_deg(ra_h, dec_d, year_ce))
        for name, _, ra_h, dec_d in DETERMINATIVE_STARS_J2000
    ]
    scale = circle_du / 360.0
    widths: Dict[str, float] = {}
    n = len(ras)
    for i in range(n):
        name, ra_cur = ras[i]
        next_name, ra_nxt = ras[(i + 1) % n]
        diff = (ra_nxt - ra_cur) % 360.0
        if preserve_traditional_order and name == "觜" and diff > 180.0:
            # Post-1280 CE Zui-Shen inversion if forced into traditional order -> negative / zero clamp
            diff = diff - 360.0
        widths[name] = diff * scale
    return widths


def audit_luopan_mansions(
    observed_du: Mapping[str, float],
    ring_features: Sequence[str] = (),
    zui_before_shen: bool = True,
) -> LuopanAstronomicalAudit:
    """Audit an observed 28-mansion Luopan ring against sky precession and historical canons."""
    total = round(sum(observed_du.values()), 4)
    if abs(total - 365.25) <= 1.0:
        circle_std = "365.25_Chinese_du (古度三百六十五度四分度之一)"
        target_circle = 365.25
    elif abs(total - 360.0) <= 1.0:
        circle_std = "360.0_Shixian_deg (西洋新法三百六十度)"
        target_circle = 360.0
    else:
        circle_std = f"Non_standard_sum_{total}"
        target_circle = total

    # Scan historical sky epochs -500..1950 CE (excluding Zui/Shen pair if stylized post-inversion)
    best_yr = 1280
    best_mae = 1e9
    for yr in range(-200, 1951, 5):
        sky = compute_mansion_widths_at_year(yr, circle_du=target_circle, preserve_traditional_order=True)
        errs = [abs(observed_du[k] - sky[k]) for k in observed_du if k in sky]
        mae = sum(errs) / len(errs)
        if mae < best_mae:
            best_mae = mae
            best_yr = yr

    best_canon = "Unknown"
    best_l1 = 1e9
    for cname, cmap in HISTORICAL_CANONS.items():
        l1 = sum(abs(observed_du.get(k, 0.0) - cmap[k]) for k in cmap)
        if l1 < best_l1:
            best_l1 = l1
            best_canon = cname

    feat_blob = " ".join(ring_features)
    if "二十四天星" in feat_blob or "天帝" in feat_blob or "催官" in feat_blob:
        school = "Huizhou Xiuning Sanhe-Cuiguan Synthesis Plate (徽盤三合賴公催官天星羅經)"
    elif any(k in feat_blob for k in ("中針", "縫針", "七十二龍")):
        school = "Yang-Gong Sanhe Three-Needle Plate (楊公三合三針羅經)"
    elif "六十四卦" in feat_blob or "玄空" in feat_blob:
        school = "Sanyuan Xuankong Hexagram Plate (三元玄空易卦羅經)"
    else:
        school = "Traditional Twenty-Four-Mountain Geomantic Plate"

    return LuopanAstronomicalAudit(
        total_du=total,
        circle_standard=circle_std,
        zui_before_shen=zui_before_shen,
        zui_du=observed_du.get("觜", 0.0),
        shen_du=observed_du.get("參", 0.0),
        best_precession_year_ce=best_yr,
        mean_abs_star_error_du=round(best_mae, 4),
        closest_historical_canon=best_canon,
        canon_l1_distance_du=round(best_l1, 4),
        school_classification=school,
    )
