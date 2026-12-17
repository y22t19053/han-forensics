# SPDX-License-Identifier: AGPL-3.0-only
"""Blade 2 — Zero-Parameter Guangyun Hypergraph Court & Historical [TPQ, TAQ] Solver.

Contains two deterministic mathematical engines:
  1. Guangyun Fanqie Polyphonic Conflict & Component Analyzer:
     Parses BYVoid/ytenx SieuxYonh.txt (3,874 xiaoyun) and Dzih.txt (25,334 entries),
     quantifies exact polyphonic upper-speller (反切上字) and lower-speller (反切下字)
     ambiguity rates, and proves why naive character-level equivalence (post-1842
     manual fanqie linking without polyphonic edge cuts) collapses distinct initials.
  2. Historical [TPQ, TAQ] Inequality, 60-Jiazi Sexagenary & Qing Taboo-Character Court:
     Verifies reign-year + sexagenary-cycle congruences (catching forged or misread
     colophons) and intersects cited-work dates with Qing imperial taboo characters
     (玄/燁/胤/禛/弘/曆/顒/琰/旻/寧/奕/詝/載/淳).
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple


STEMS = "甲乙丙丁戊己庚辛壬癸"
BRANCHES = "子丑寅卯辰巳午未申酉戌亥"
JIAZI_60 = [STEMS[i % 10] + BRANCHES[i % 12] for i in range(60)]

# Reign start Gregorian years (year 1 of each Ming/Qing reign)
REIGN_START_YEARS: Dict[str, int] = {
    "洪武": 1368, "永樂": 1403, "宣德": 1426, "正統": 1436, "成化": 1465,
    "弘治": 1488, "正德": 1506, "嘉靖": 1522, "隆慶": 1567, "萬曆": 1573,
    "天啟": 1621, "崇禎": 1628, "順治": 1644, "康熙": 1662, "雍正": 1723,
    "乾隆": 1736, "嘉慶": 1796, "道光": 1821, "咸豐": 1851, "同治": 1862,
    "光緒": 1875, "宣統": 1909,
}

# Qing Imperial Personal-Name Taboo Characters (避讳本字 -> 始讳年份)
QING_TABOO_ONSET: Dict[str, Tuple[str, int]] = {
    "玄": ("康熙聖祖玄燁", 1662),
    "燁": ("康熙聖祖玄燁", 1662),
    "胤": ("雍正世宗胤禛", 1723),
    "禛": ("雍正世宗胤禛", 1723),
    "弘": ("乾隆高宗弘曆", 1736),
    "曆": ("乾隆高宗弘曆", 1736),
    "顒": ("嘉慶仁宗顒琰（後改顒->颙）", 1796),
    "琰": ("嘉慶仁宗顒琰", 1796),
    "旻": ("道光宣宗旻寧", 1821),
    "寧": ("道光宣宗旻寧", 1821),
    "奕": ("咸豐文宗奕詝（命不必避奕）", 1851),
    "詝": ("咸豐文宗奕詝", 1851),
    "載": ("同治穆宗載淳（不避載）", 1862),
    "淳": ("同治穆宗載淳", 1862),
    "湉": ("光緒德宗載湉", 1875),
}

# Verified benchmark publication anchors for cited works
CANON_TPQ_ANCHORS: Dict[str, int] = {
    "魯府禁方": 1594,
    "針灸大成": 1601,
    "審視瑤函": 1644,
    "本草從新": 1757,
    "喉科指掌": 1757,
    "引痘略": 1817,
    "萬病回春": 1587,
    "古今醫鑑": 1576,
    "壽世保元": 1615,
    "二如亭群芳譜": 1621,
    "花鏡": 1688,
    "達生編": 1715,
    "暎咭唎國新出種痘奇書": 1805,
    "醫林改錯": 1830,
    "全體新論": 1851,
    "婦嬰新說": 1858,
    "裹紮新法": 1872,
}


def gregorian_year_to_jiazi(year: int) -> str:
    """Return exact sexagenary stem-branch for a Gregorian year (e.g. 1843 -> 癸卯)."""
    return JIAZI_60[(year - 4) % 60]


def verify_reign_jiazi_colophon(reign: str, reign_year: int, stated_jiazi: Optional[str] = None) -> Dict[str, object]:
    """Convert Ming/Qing reign year to Gregorian year and check sexagenary congruence."""
    if reign not in REIGN_START_YEARS:
        raise KeyError(f"Unsupported reign title: {reign}")
    if reign_year < 1:
        raise ValueError("reign_year must be >= 1")
    greg_year = REIGN_START_YEARS[reign] + reign_year - 1
    expected_jz = gregorian_year_to_jiazi(greg_year)
    congruent = True if stated_jiazi is None else (stated_jiazi == expected_jz)
    return {
        "reign": reign,
        "reign_year": reign_year,
        "gregorian_year": greg_year,
        "expected_jiazi": expected_jz,
        "stated_jiazi": stated_jiazi,
        "jiazi_congruent": congruent,
    }


@dataclass(frozen=True)
class ChronologyVerdict:
    tpq: Optional[int]
    taq: Optional[int]
    consistent: bool
    witnesses: Tuple[str, ...]


def solve_chronology_bounds(
    cited_titles: Iterable[str] = (),
    colophon_reign_dates: Iterable[Tuple[str, int, Optional[str]]] = (),
    avoided_taboo_chars: Iterable[str] = (),
    unavoided_taboo_chars_strict: Iterable[str] = (),
    explicit_taq: Optional[int] = None,
) -> ChronologyVerdict:
    """Intersect bibliographic TPQs, reign/Jiazi colophons, and taboo constraints."""
    tpq: Optional[int] = None
    taq: Optional[int] = explicit_taq
    witnesses: List[str] = []
    consistent = True

    for title in cited_titles:
        if title in CANON_TPQ_ANCHORS:
            yr = CANON_TPQ_ANCHORS[title]
            tpq = yr if tpq is None else max(tpq, yr)
            witnesses.append(f"Cites《{title}》=> TPQ >= {yr}")

    for reign, r_yr, jz in colophon_reign_dates:
        res = verify_reign_jiazi_colophon(reign, r_yr, jz)
        yr = int(res["gregorian_year"])
        if not res["jiazi_congruent"]:
            consistent = False
            witnesses.append(
                f"CONFLICT: {reign}{r_yr}年 = {yr} CE ({res['expected_jiazi']}), contradicts stated {jz}"
            )
        else:
            tpq = yr if tpq is None else max(tpq, yr)
            witnesses.append(f"Colophon {reign}{r_yr}年 ({res['expected_jiazi']}) => TPQ >= {yr}")

    for ch in avoided_taboo_chars:
        if ch in QING_TABOO_ONSET:
            emp, yr = QING_TABOO_ONSET[ch]
            tpq = yr if tpq is None else max(tpq, yr)
            witnesses.append(f"Avoids taboo '{ch}' ({emp}) => TPQ >= {yr}")

    for ch in unavoided_taboo_chars_strict:
        if ch in QING_TABOO_ONSET:
            emp, yr = QING_TABOO_ONSET[ch]
            bound = yr - 1
            taq = bound if taq is None else min(taq, bound)
            witnesses.append(f"Strict official print preserves '{ch}' un-tabooed ({emp}) => TAQ <= {bound}")

    if tpq is not None and taq is not None and tpq > taq:
        consistent = False
        witnesses.append(f"INFEASIBLE_INTERVAL: TPQ ({tpq}) > TAQ ({taq})")

    return ChronologyVerdict(tpq=tpq, taq=taq, consistent=consistent, witnesses=tuple(witnesses))


class _UnionFind:
    def __init__(self, items: Iterable[int]) -> None:
        self.parent: Dict[int, int] = {x: x for x in items}

    def find(self, x: int) -> int:
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a: int, b: int) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[rb] = ra


def audit_guangyun_fanqie_hypergraph(sieux_yonh_path: Path | str, dzih_path: Path | str) -> Dict[str, object]:
    """Quantify exact polyphonic speller conflicts & naive character-transitivity collapse in Guangyun."""
    xiaoyun: Dict[int, Dict[str, str]] = {}
    with Path(sieux_yonh_path).open("r", encoding="utf-8") as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split(" ")
            # SieuxYonh.txt columns:
            # 0:id 1:rep_char 2:initial 3:rime_sub(rime+div/open) 4:yonh_mux(206-rime) 5:fanqie 6:page
            xid = int(parts[0])
            fq = parts[5] if len(parts) > 5 and parts[5] not in ("", "-", "None") else ""
            xiaoyun[xid] = {
                "rep": parts[1],
                "fanqie": fq,
                "initial": parts[2],
                "rime_div_tone": f"{parts[3]}|{parts[4]}",
                "rime_base": parts[3],
            }

    char_to_xids: Dict[str, List[int]] = defaultdict(list)
    with Path(dzih_path).open("r", encoding="utf-8") as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split(" ")
            ch = parts[0]
            xid = int(parts[1])
            if xid in xiaoyun:
                char_to_xids[ch].append(xid)

    total_xiaoyun = len(xiaoyun)
    valid_fanqie = 0
    poly_upper_count = 0
    poly_lower_count = 0
    poly_lower_base_count = 0
    upper_mismatch_if_majority = 0

    # Naive character-level equivalence graph over xiaoyun + upper-speller characters:
    uf_naive = _UnionFind(xiaoyun.keys())
    char_anchor_xid: Dict[str, int] = {}
    for ch, xids in char_to_xids.items():
        first = xids[0]
        char_anchor_xid[ch] = first
        for other in xids[1:]:
            uf_naive.union(first, other)

    # Cut-protected linking (only link through monophonic upper spellers with unique initial):
    uf_monophonic = _UnionFind(xiaoyun.keys())
    poly_upper_examples: List[str] = []

    for xid, info in sorted(xiaoyun.items()):
        fq = info["fanqie"]
        if len(fq) != 2:
            continue
        valid_fanqie += 1
        up_ch, lo_ch = fq[0], fq[1]

        up_xids = char_to_xids.get(up_ch, [])
        up_initials: Set[str] = {xiaoyun[u]["initial"] for u in up_xids}
        if len(up_initials) > 1:
            poly_upper_count += 1
            if len(poly_upper_examples) < 8:
                poly_upper_examples.append(
                    f"#{xid} {info['rep']} ({fq}切, true={info['initial']}): 上字'{up_ch}' spans {sorted(up_initials)}"
                )
        elif len(up_initials) == 1 and up_xids:
            uf_monophonic.union(xid, up_xids[0])

        if up_ch in char_anchor_xid:
            uf_naive.union(xid, char_anchor_xid[up_ch])

        if up_xids:
            counts: Dict[str, int] = defaultdict(int)
            for u in up_xids:
                counts[xiaoyun[u]["initial"]] += 1
            maj_init = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
            if maj_init != info["initial"]:
                upper_mismatch_if_majority += 1

        lo_xids = char_to_xids.get(lo_ch, [])
        lo_rimes: Set[str] = {xiaoyun[v]["rime_div_tone"] for v in lo_xids}
        if len(lo_rimes) > 1:
            poly_lower_count += 1
        lo_bases: Set[str] = {xiaoyun[v]["rime_base"] for v in lo_xids}
        if len(lo_bases) > 1:
            poly_lower_base_count += 1

    true_initials = {v["initial"] for v in xiaoyun.values()}
    comp_to_inits_naive: Dict[int, Set[str]] = defaultdict(set)
    comp_to_inits_mono: Dict[int, Set[str]] = defaultdict(set)
    for xid, info in xiaoyun.items():
        comp_to_inits_naive[uf_naive.find(xid)].add(info["initial"])
        comp_to_inits_mono[uf_monophonic.find(xid)].add(info["initial"])

    naive_contaminated = sum(1 for s in comp_to_inits_naive.values() if len(s) > 1)
    mono_contaminated = sum(1 for s in comp_to_inits_mono.values() if len(s) > 1)

    return {
        "total_xiaoyun": total_xiaoyun,
        "valid_2char_fanqie": valid_fanqie,
        "distinct_true_initials": len(true_initials),
        "polyphonic_upper_speller_edges": poly_upper_count,
        "polyphonic_upper_speller_pct": round(100.0 * poly_upper_count / max(valid_fanqie, 1), 2),
        "polyphonic_lower_speller_edges": poly_lower_count,
        "polyphonic_lower_speller_pct": round(100.0 * poly_lower_count / max(valid_fanqie, 1), 2),
        "polyphonic_lower_rime_base_edges": poly_lower_base_count,
        "polyphonic_lower_rime_base_pct": round(100.0 * poly_lower_base_count / max(valid_fanqie, 1), 2),
        "majority_reading_upper_conflicts": upper_mismatch_if_majority,
        "naive_transitivity_components": len(comp_to_inits_naive),
        "naive_multi_initial_contaminated_components": naive_contaminated,
        "largest_naive_collapsed_initial_set_size": max(len(s) for s in comp_to_inits_naive.values()),
        "monophonic_cut_components": len(comp_to_inits_mono),
        "monophonic_contaminated_components": mono_contaminated,
        "sample_polyphonic_upper_witnesses": poly_upper_examples,
    }
