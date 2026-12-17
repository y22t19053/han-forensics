# SPDX-License-Identifier: AGPL-3.0-only
"""Blade 4 — Traditional Medicine & Five-Arts (山·医·命·相·卜) Manuscript Forensics.

Core domain engine of Project Breaking Ground (破土计划) for rescuing uncatalogued
overseas Chinese medical, materia medica, acupuncture, geomantic, calendrical,
and Daoist liturgical manuscripts:
  1. Five-Arts (山·医·命·相·卜) Taxonomy & Cross-Art Hybrid Classifier.
  2. Materia Medica Regional/Chronological Alias, Suzhou Apothecary Numeral &
     Woodblock Pharmacy Colophon Scanner (separating woodblock prints from MSS).
  3. Meridian Acupoint Variant Normalizer & Nine-Needles (九針) Forensic Verifier.
  4. Western Catalog Romanization Trap Detector (author-byline-as-title,
     publisher-imprint-as-title, and right-to-left pill-wrapper header reversals).
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Sequence, Tuple


FIVE_ARTS_ORDER: Tuple[str, ...] = ("山", "医", "命", "相", "卜")

FIVE_ARTS_LEXICON: Dict[str, Tuple[str, ...]] = {
    "山": (
        "發奏", "金科", "靈寶", "天尊", "琳琅振响", "琳瑯振响", "十方肅靜",
        "學道希仙", "九靈三精", "導引", "吐納", "內丹", "種子秘訣", "養胎", "胎形",
    ),
    "医": (
        "脈訣", "脉訣", "本草", "藥性賦", "珍珠囊", "醫方", "明堂圖", "針灸", "鍼灸",
        "九針", "九鍼", "鑱針", "鍉針", "審視瑤函", "眼科", "銀海精微", "瘡瘍",
        "重舌", "蓮花舌", "醫林改錯", "臟腑", "種痘", "牛痘", "引痘", "達生編",
        "散毒丸", "千金寶要", "祝由", "厥陰", "請發良方", "截瘧", "和氣平胃散",
        "喉科", "癰疽", "灸經", "全體新論", "全體須知", "西醫五種", "婦嬰新說",
        "外科", "裹紮法", "防疫", "煎服", "照方", "紅棉花", "抱木神", "潞參", "皂礬", "炮姜",
        "肚病", "痞瘡", "痞癊",
    ),
    "命": (
        "正月生人", "二月生人", "三月生人", "四柱", "八字", "祿命", "紫微",
        "小兒關煞", "關煞", "推步", "命宮",
    ),
    "相": (
        "陽基", "陽宅", "堪輿", "玉尺經", "天星屬火土", "沒骨", "龍脈",
        "坤井", "天井", "五黃", "修造", "形巒", "砂水", "geomancy", "fengshui",
    ),
    "卜": (
        "通書", "玉匣記", "奇門", "遁甲", "仙方第", "金花廟", "金華廟", "金華將軍仙方",
        "金花將軍仙方", "祝由十三科", "敕令", "起犯", "擇吉", "日書", "靈籤",
        "divination slips", "almanac",
    ),
}

MATERIA_MEDICA_MARKERS: Dict[str, Tuple[str, str, Optional[int], str]] = {
    "潞參": (
        "上黨潞黨參 (Codonopsis pilosula)",
        "Shanxi / Qing national apothecary circulation",
        1757,
        "Differentiated as Lu-shen / Shangdang-shen in mid-Qing materia medica (cf. 1757 本草從新)",
    ),
    "紅棉花": (
        "木棉花 (Bombax ceiba flower)",
        "Lingnan / Guangdong (粵東)",
        None,
        "Characteristic Cantonese damp-heat clearing herb on Lingnan temple prescriptions",
    ),
    "抱木神": (
        "抱木茯神 (Poria cum Pini Radice)",
        "Traditional Chinese apothecary",
        None,
        "Apothecary shorthand for pine-root Poria calmative",
    ),
    "人中白": (
        "人中白 (Calamitas Urinae Hominis)",
        "Traditional external/throat medicine",
        None,
        "Used in oral/tongue ulcer blowing powders (吹藥)",
    ),
    "紫雪": (
        "紫雪丹/紫雪散",
        "Traditional febrile & sublingual emergency",
        None,
        "Applied topically to acute sublingual swelling (重舌癰)",
    ),
    "皂礬": (
        "皂礬/綠礬 (Melanteritum)",
        "Traditional mineral materia medica",
        None,
        "Mineral astringent/anti-parasitic agent",
    ),
    "馬百良": (
        "佛山馬百良貴寧堂 (Ma Pak Leung Kwai Ning Tong)",
        "Foshan / Canton (粵東佛山鎮)",
        1822,
        "Cantonese patent-medicine house founded Daoguang 2 (1822)",
    ),
}

WOODBLOCK_STUDIO_IMPRINTS: Tuple[str, ...] = (
    "宏盛堂藏板", "二酉堂藏板", "梅青樓", "永順堂", "賈詠笙敬刊", "上海掃葉山房校印", "掃葉山房", "兼善堂敬刊",
    "小蓬仙館藏板", "文經堂藏板", "載經堂書坊藏板", "桂林書院藏板", "翟教化堂藏板",
    "墨海書館", "積玉圃", "重鐫", "新鐫", "刷印", "刷送",
)

SUZHOU_NUMERALS_RE = re.compile(r"[〡〢〣〤〥〦〧〨〩〸〹〺]+")

ACUPOINT_VARIANT_MAP: Dict[str, str] = {
    "地机": "地機",
    "胷鄉": "胸鄉",
    "周荣": "周榮",
    "中冲": "中衝",
    "少冲": "少衝",
    "關冲": "關衝",
}

SPLEEN_MERIDIAN_21: Tuple[str, ...] = (
    "隱白", "大都", "太白", "公孫", "商丘", "三陰交", "漏谷",
    "地機", "陰陵泉", "血海", "箕門", "衝門", "府舍", "腹結",
    "大橫", "腹哀", "食竇", "天谿", "胸鄉", "周榮", "大包",
)

CLASSICAL_NINE_NEEDLES: Tuple[str, ...] = (
    "鑱針", "圓針", "鍉針", "鋒針", "鈹針", "員利針", "毫針", "長針", "大針",
)


@dataclass(frozen=True)
class FangjiWushuReport:
    arts_detected: Tuple[str, ...]
    is_cross_art_hybrid: bool
    primary_domain: str
    matched_anchors: Dict[str, Tuple[str, ...]]
    materia_medica_hits: Tuple[Dict[str, object], ...]
    woodblock_imprint_hits: Tuple[str, ...]
    has_suzhou_apothecary_numerals: bool
    inferred_tpq: Optional[int]
    inferred_region: Optional[str]


def classify_fangji_wushu_text(text: str) -> FangjiWushuReport:
    """Classify text across the Five Arts (山·医·命·相·卜) and extract materia medica & imprint markers."""
    matched: Dict[str, Tuple[str, ...]] = {}
    low_text = text.lower()
    for art in FIVE_ARTS_ORDER:
        hits = tuple(
            kw for kw in FIVE_ARTS_LEXICON[art]
            if (kw in low_text if kw.isascii() else kw in text)
        )
        if hits:
            matched[art] = hits

    arts = tuple(a for a in FIVE_ARTS_ORDER if a in matched)
    if not arts:
        primary = "NON_WUSHU_GENERAL"
    elif len(arts) == 1:
        primary = f"WUSHU_{arts[0]}"
    else:
        primary = "WUSHU_HYBRID_" + "x".join(arts)

    mm_hits: List[Dict[str, object]] = []
    tpq: Optional[int] = None
    region: Optional[str] = None
    for tok, (canon, reg, yr, note) in MATERIA_MEDICA_MARKERS.items():
        if tok in text:
            mm_hits.append({"token": tok, "canonical": canon, "region": reg, "tpq": yr, "note": note})
            if yr is not None:
                tpq = yr if tpq is None else max(tpq, yr)
            if region is None and ("粵東" in reg or "Shanxi" in reg):
                region = reg

    imprints = tuple(imp for imp in WOODBLOCK_STUDIO_IMPRINTS if imp in text)
    has_suzhou = bool(SUZHOU_NUMERALS_RE.search(text))

    return FangjiWushuReport(
        arts_detected=arts,
        is_cross_art_hybrid=len(arts) >= 2,
        primary_domain=primary,
        matched_anchors=matched,
        materia_medica_hits=tuple(mm_hits),
        woodblock_imprint_hits=imprints,
        has_suzhou_apothecary_numerals=has_suzhou,
        inferred_tpq=tpq,
        inferred_region=region,
    )


def normalize_acupoint_tokens(tokens: Iterable[str]) -> List[str]:
    """Normalize folk/vulgar brush variants of Chinese acupoint names to canonical form."""
    return [ACUPOINT_VARIANT_MAP.get(raw.strip(), raw.strip()) for raw in tokens if raw.strip()]


def verify_acupuncture_terminology(text_or_tokens: str | Sequence[str]) -> Dict[str, object]:
    """Verify Spleen Meridian 21-point completeness and Nine-Needles (九針) terminology."""
    blob = text_or_tokens if isinstance(text_or_tokens, str) else " ".join(normalize_acupoint_tokens(text_or_tokens))
    blob = blob.replace("鍼", "針")
    for k, v in ACUPOINT_VARIANT_MAP.items():
        blob = blob.replace(k, v)
    spleen_found = [pt for pt in SPLEEN_MERIDIAN_21 if pt in blob]
    needles_found = [nd for nd in CLASSICAL_NINE_NEEDLES if nd in blob]
    return {
        "spleen_meridian_matched_count": len(spleen_found),
        "spleen_meridian_complete_21": len(spleen_found) == 21,
        "spleen_meridian_missing": [pt for pt in SPLEEN_MERIDIAN_21 if pt not in spleen_found],
        "nine_needles_matched": needles_found,
        "nine_needles_count": len(needles_found),
    }


def audit_catalog_romanization_traps(catalog_title: str, raw_header_chars: str = "") -> List[str]:
    """Detect systemic Western cataloguing errors on Chinese medical & Five-Arts holdings."""
    flags: List[str] = []
    low = catalog_title.lower()
    if "wang ch'ing-jen chu" in low or "yu-t'ien wang" in low:
        flags.append(
            "AUTHOR_BYLINE_MISTAKEN_FOR_TITLE: '玉田王清任著' is the author line of Wang Qingren's 1830《醫林改錯》"
        )
    if "mo-hai shu-kuan" in low:
        flags.append(
            "PUBLISHER_IMPRINT_MISTAKEN_FOR_TITLE: '江蘇上海墨海書館' is the London Missionary Society Press imprint"
        )
    if "yu-kan szu ying" in low:
        flags.append(
            "RTL_PHARMACY_HEADER_MISREAD_LTR: 'Yu-kan szu ying' misreads right-to-left header '熊膽散毒丸' (丸毒散膽熊)"
        )
    cleaned_hdr = raw_header_chars.strip()
    if (
        len(cleaned_hdr) >= 4
        and cleaned_hdr[0] in {"丸", "散", "膏", "丹", "湯", "飲"}
        and cleaned_hdr[-1] not in {"丸", "散", "膏", "丹"}
    ):
        flags.append(
            f"RTL_DOSAGE_FORM_REVERSAL: Leading '{cleaned_hdr[0]}' indicates right-to-left header -> '{cleaned_hdr[::-1]}'"
        )
    return flags
