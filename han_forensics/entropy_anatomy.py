# SPDX-License-Identifier: AGPL-3.0-only
"""Blade 3 — Deterministic Prose Entropy & Boilerplate-Collapse Diagnostics.

Interoperable with y22t19053/novel-lint. Measures 6 aggregate structural invariants
to separate high-entropy natural / classical Chinese prose from low-variance
bureaucratic or generative boilerplate ("八股熵坍缩") without targeting individuals.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass, asdict
from typing import Dict, List, Sequence


CLAUSE_SPLIT_RE = re.compile(r"[，。；！？、,.;!?\n]+")
CJK_CHAR_RE = re.compile(r"[\u4e00-\u9fff]")

NOMINALIZATION_PATTERNS = (
    r"进行[^，。；！？]{1,8}的",
    r"实现[^，。；！？]{1,8}化",
    r"在[^，。；！？]{2,14}的背景下",
    r"作为[^，。；！？]{1,10}而言",
    r"构建|赋能|抓手|场域|维度|范式|生态位|闭环|耦合|话语体系|底层逻辑|顶层设计",
)

TEMPLATE_CONNECTORS = (
    "不仅如此",
    "总而言之",
    "综上所述",
    "值得注意的是",
    "显而易见",
    "不可否认",
    "毋庸置疑",
    "与此同时",
    "换句话说",
    "从某种意义上说",
    "一方面",
    "另一方面",
)


@dataclass(frozen=True)
class ProseEntropyProfile:
    cjk_char_count: int
    clause_count: int
    clause_length_cv: float
    mattr_50: float
    char_bigram_cond_entropy_bits: float
    nominalization_per_1k_chars: float
    template_connector_per_1k_chars: float
    boilerplate_collapse_index: float


def _compute_mattr(chars: Sequence[str], window: int = 50) -> float:
    n = len(chars)
    if n == 0:
        return 0.0
    if n <= window:
        return len(set(chars)) / float(n)
    counts: Counter[str] = Counter(chars[:window])
    distinct_sum = len(counts)
    for i in range(window, n):
        out_c = chars[i - window]
        in_c = chars[i]
        counts[out_c] -= 1
        if counts[out_c] == 0:
            del counts[out_c]
        counts[in_c] += 1
        distinct_sum += len(counts)
    return distinct_sum / float((n - window + 1) * window)


def _compute_char_bigram_cond_entropy(chars: Sequence[str]) -> float:
    if len(chars) < 2:
        return 0.0
    unigrams: Counter[str] = Counter(chars[:-1])
    bigrams: Counter[tuple[str, str]] = Counter(zip(chars[:-1], chars[1:]))
    total = float(len(chars) - 1)
    h = 0.0
    for (c1, _c2), b_cnt in bigrams.items():
        p_joint = b_cnt / total
        p_cond = b_cnt / float(unigrams[c1])
        h -= p_joint * math.log2(p_cond)
    return h


def analyze_prose_entropy(text: str) -> ProseEntropyProfile:
    """Compute 6 deterministic syntactic & information-theoretic prose invariants."""
    chars = CJK_CHAR_RE.findall(text)
    n_chars = len(chars)
    raw_clauses = [CJK_CHAR_RE.findall(seg) for seg in CLAUSE_SPLIT_RE.split(text)]
    clause_lens = [len(c) for c in raw_clauses if len(c) > 0]

    if len(clause_lens) >= 2:
        mean_len = sum(clause_lens) / float(len(clause_lens))
        var_len = sum((x - mean_len) ** 2 for x in clause_lens) / float(len(clause_lens))
        cv = math.sqrt(var_len) / max(mean_len, 1e-6)
    else:
        cv = 0.0

    mattr = _compute_mattr(chars, window=50)
    cond_h = _compute_char_bigram_cond_entropy(chars)

    scale = 1000.0 / max(n_chars, 1)
    nom_hits = sum(len(re.findall(pat, text)) for pat in NOMINALIZATION_PATTERNS)
    conn_hits = sum(text.count(tok) for tok in TEMPLATE_CONNECTORS)
    nom_rate = nom_hits * scale
    conn_rate = conn_hits * scale

    # Higher index => stronger bureaucratic / template entropy collapse (0..100 bounded)
    cadence_penalty = max(0.0, 0.55 - cv) * 45.0
    diversity_penalty = max(0.0, 0.78 - mattr) * 60.0
    jargon_penalty = min(55.0, nom_rate * 1.4 + conn_rate * 2.2)
    bci = min(100.0, round(cadence_penalty + diversity_penalty + jargon_penalty, 2))

    return ProseEntropyProfile(
        cjk_char_count=n_chars,
        clause_count=len(clause_lens),
        clause_length_cv=round(cv, 4),
        mattr_50=round(mattr, 4),
        char_bigram_cond_entropy_bits=round(cond_h, 4),
        nominalization_per_1k_chars=round(nom_rate, 2),
        template_connector_per_1k_chars=round(conn_rate, 2),
        boilerplate_collapse_index=bci,
    )
