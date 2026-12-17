# SPDX-License-Identifier: AGPL-3.0-only
"""Blade 3 Extension — Local GPU Causal-LM Token-Surprisal Variance & Burstiness Scanner.

Interoperable with y22t19053/novel-lint (v0.3.0). Evaluates aggregate token-level
self-information dynamics s_t = -log2 P(x_t | x_<t) on a local HuggingFace causal LM
(FP16 on CUDA when available, e.g. RTX 4060 8GB, or deterministic Kneser-Ney/Dirichlet
character-bigram surprisal fallback when PyTorch/Transformers are absent).

Policy Guardrail:
  Outputs strictly corpus/document-level aggregate information-theoretic statistics
  and mechanical prose-lint counters; never profiles or attributes named living individuals.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import asdict, dataclass
import math
import re
from typing import Dict, List, Optional, Sequence

import numpy as np

from han_forensics.entropy_anatomy import CJK_CHAR_RE, CLAUSE_SPLIT_RE, analyze_prose_entropy


SIMILE_RE = re.compile(r"像[^，。；！？]{1,12}(?:一样|一般|似的)|如同|仿佛|好似")
DIRECT_EMOTION_RE = re.compile(r"(?:他|她|我|心中|心里)(?:很|非常|十分|无比|格外)?(?:难过|悲伤|愤怒|高兴|痛苦|绝望|害怕|焦虑)")
SENTENCE_END_RE = re.compile(r"[。！？!?]+")


@dataclass(frozen=True)
class SurprisalBurstinessProfile:
    backend: str
    model_id: str
    device: str
    evaluated_tokens: int
    mean_surprisal_bits: float
    surprisal_std_bits: float
    surprisal_cv: float
    surprisal_burstiness: float
    surprisal_lag1_autocorr: float
    rolling16_iqr_bits: float
    novel_lint_short_sentence_ratio: float
    novel_lint_simile_per_1k: float
    novel_lint_direct_emotion_per_1k: float
    novel_lint_semicolon_overload_sentences: int
    boilerplate_collapse_index: float


def _novel_lint_mechanical_counters(text: str, cjk_count: int) -> Dict[str, float | int]:
    """Compute mechanical prose-lint counters interoperable with y22t19053/novel-lint writing_scan.py."""
    scale = 1000.0 / max(cjk_count, 1)
    raw_sents = [s.strip() for s in SENTENCE_END_RE.split(text) if CJK_CHAR_RE.search(s)]
    short_sents = sum(1 for s in raw_sents if len(CJK_CHAR_RE.findall(s)) < 8)
    short_ratio = short_sents / float(max(len(raw_sents), 1))
    simile_rate = len(SIMILE_RE.findall(text)) * scale
    emotion_rate = len(DIRECT_EMOTION_RE.findall(text)) * scale
    semi_overload = sum(1 for s in raw_sents if s.count("；") + s.count(";") >= 3)
    return {
        "short_sentence_ratio": round(short_ratio, 4),
        "simile_per_1k": round(simile_rate, 2),
        "direct_emotion_per_1k": round(emotion_rate, 2),
        "semicolon_overload_sentences": int(semi_overload),
    }


def _summarize_surprisal_series(
    surprisals_bits: np.ndarray,
    text: str,
    backend: str,
    model_id: str,
    device: str,
) -> SurprisalBurstinessProfile:
    ent = analyze_prose_entropy(text)
    nl = _novel_lint_mechanical_counters(text, ent.cjk_char_count)

    if surprisals_bits.size == 0:
        return SurprisalBurstinessProfile(
            backend=backend,
            model_id=model_id,
            device=device,
            evaluated_tokens=0,
            mean_surprisal_bits=0.0,
            surprisal_std_bits=0.0,
            surprisal_cv=0.0,
            surprisal_burstiness=0.0,
            surprisal_lag1_autocorr=0.0,
            rolling16_iqr_bits=0.0,
            novel_lint_short_sentence_ratio=float(nl["short_sentence_ratio"]),
            novel_lint_simile_per_1k=float(nl["simile_per_1k"]),
            novel_lint_direct_emotion_per_1k=float(nl["direct_emotion_per_1k"]),
            novel_lint_semicolon_overload_sentences=int(nl["semicolon_overload_sentences"]),
            boilerplate_collapse_index=ent.boilerplate_collapse_index,
        )

    s = surprisals_bits.astype(np.float64)
    mu = float(np.mean(s))
    sd = float(np.std(s))
    cv = sd / max(mu, 1e-6)
    burst = (sd - mu) / max(sd + mu, 1e-6)

    if s.size >= 3 and sd > 1e-6:
        s0, s1 = s[:-1] - np.mean(s[:-1]), s[1:] - np.mean(s[1:])
        denom = float(np.linalg.norm(s0) * np.linalg.norm(s1))
        ac1 = float(np.dot(s0, s1) / denom) if denom > 1e-9 else 0.0
    else:
        ac1 = 0.0

    win = min(16, int(s.size))
    if win >= 4 and s.size >= win:
        kernel = np.ones(win, dtype=np.float64) / float(win)
        roll = np.convolve(s, kernel, mode="valid")
        q75, q25 = np.percentile(roll, [75.0, 25.0])
        iqr = float(q75 - q25)
    else:
        q75, q25 = np.percentile(s, [75.0, 25.0])
        iqr = float(q75 - q25)

    return SurprisalBurstinessProfile(
        backend=backend,
        model_id=model_id,
        device=device,
        evaluated_tokens=int(s.size),
        mean_surprisal_bits=round(mu, 4),
        surprisal_std_bits=round(sd, 4),
        surprisal_cv=round(cv, 4),
        surprisal_burstiness=round(burst, 4),
        surprisal_lag1_autocorr=round(ac1, 4),
        rolling16_iqr_bits=round(iqr, 4),
        novel_lint_short_sentence_ratio=float(nl["short_sentence_ratio"]),
        novel_lint_simile_per_1k=float(nl["simile_per_1k"]),
        novel_lint_direct_emotion_per_1k=float(nl["direct_emotion_per_1k"]),
        novel_lint_semicolon_overload_sentences=int(nl["semicolon_overload_sentences"]),
        boilerplate_collapse_index=ent.boilerplate_collapse_index,
    )


def _fallback_char_surprisal_bits(text: str, alpha: float = 0.25) -> np.ndarray:
    """Deterministic causal character-bigram predictive surprisal fallback (0 GPU required)."""
    tokens = [ch for ch in text if not ch.isspace()]
    if len(tokens) < 2:
        return np.zeros(0, dtype=np.float64)
    vocab_size = max(len(set(tokens)), 64)
    uni: Counter[str] = Counter()
    bi: Counter[tuple[str, str]] = Counter()
    out: List[float] = []
    for i in range(1, len(tokens)):
        prev_c, cur_c = tokens[i - 1], tokens[i]
        uni[prev_c] += 1
        p = (bi[(prev_c, cur_c)] + alpha) / (uni[prev_c] + alpha * vocab_size)
        out.append(-math.log2(max(p, 1e-12)))
        bi[(prev_c, cur_c)] += 1
    return np.asarray(out, dtype=np.float64)


class LocalCausalSurprisalScanner:
    """Reusable local HuggingFace CausalLM wrapper (FP16 on RTX CUDA, graceful CPU/stdlib fallback)."""

    def __init__(self, model_name: str = "gpt2-medium", force_fallback: bool = False) -> None:
        self.model_name = model_name
        self.force_fallback = force_fallback
        self._torch = None
        self._tok = None
        self._mdl = None
        self.device = "cpu"
        self.backend = "causal_char_dirichlet_fallback"

        if not force_fallback:
            try:
                import torch  # type: ignore
                from transformers import AutoModelForCausalLM, AutoTokenizer  # type: ignore

                self._torch = torch
                self.device = "cuda" if torch.cuda.is_available() else "cpu"
                dt = torch.float16 if self.device == "cuda" else torch.float32
                try:
                    self._tok = AutoTokenizer.from_pretrained(model_name, local_files_only=True)
                    self._mdl = AutoModelForCausalLM.from_pretrained(
                        model_name, local_files_only=True, dtype=dt
                    ).to(self.device)
                except OSError:
                    self._tok = AutoTokenizer.from_pretrained(model_name)
                    self._mdl = AutoModelForCausalLM.from_pretrained(model_name, dtype=dt).to(self.device)
                self._mdl.eval()
                self.backend = "transformers.causal_lm"
            except Exception:
                self._torch = None
                self._tok = None
                self._mdl = None
                self.device = "cpu"
                self.backend = "causal_char_dirichlet_fallback"

    def scan_text(self, text: str, max_tokens: int = 768) -> SurprisalBurstinessProfile:
        if self.backend != "transformers.causal_lm" or self._torch is None or self._tok is None or self._mdl is None:
            s_bits = _fallback_char_surprisal_bits(text)
            return _summarize_surprisal_series(s_bits, text, self.backend, "char-bigram-dirichlet", "cpu")

        torch = self._torch
        enc = self._tok(text, return_tensors="pt", truncation=True, max_length=max_tokens)
        ids = enc["input_ids"].to(self.device)
        if ids.size(1) < 2:
            return _summarize_surprisal_series(
                np.zeros(0, dtype=np.float64), text, self.backend, self.model_name, self.device
            )

        with torch.inference_mode():
            logits = self._mdl(input_ids=ids).logits[:, :-1, :].float()
            targets = ids[:, 1:].unsqueeze(-1)
            log_probs_nat = logits.gather(-1, targets).squeeze(-1) - torch.logsumexp(logits, dim=-1)
            surprisal_bits = (-log_probs_nat.squeeze(0) / math.log(2.0)).detach().cpu().numpy()

        return _summarize_surprisal_series(surprisal_bits, text, self.backend, self.model_name, self.device)


# Anonymized Public-Domain Classical vs Synthetic Boilerplate Benchmark Fixtures
BENCHMARK_FIXTURES: Dict[str, Sequence[str]] = {
    "public_domain_classical_prose": (
        "四明張君世賢，字天成者，圖註難經，予既為作叙矣。呂公併取其圖註脉訣，梓而行之。"
        "余閱醫鑑、回春、仙方、神彀、魯府禁方諸書，不覺憮然嘆曰：非有天資極高者，曷能窺其藩哉！"
        "截瘧用常山、草果、檳榔、柴胡；補氣用潞參、雲苓、白朮、炙草，生薑三片為引。",
        "猓玀本盧鹿，在威寧等處。蜀漢時有濟火者，從武侯破孟獲有功，封羅甸國王，元明內附，授宣慰使。"
        "國朝康熙三年改土歸流，置威寧府；雍正七年改州，隸大定府。夷人重約信，尚盟誓，女人辮髮青布纏首，帶銀梅花貼額。",
        "板印書籍，唐人尚未盛為之。自馮瀛王始印五經，已後典籍皆為板本。慶曆中，有布衣畢昇，又為活板。"
        "其法用膠泥刻字，薄如錢唇，每字為一印，火燒令堅。先設一鐵板，其上以松脂、蠟和紙灰之類冒之。",
    ),
    "synthetic_bureaucratic_boilerplate": (
        "在當代文化場域的背景下，值得注意的是，我們不僅要進行話語體系的構建，而且要實現審美維度的全面賦能。"
        "一方面，作為敘事生態位的底層邏輯而言，需要進行範式轉型的核心抓手；另一方面，總而言之，通過頂層設計的閉環耦合，"
        "顯而易見能夠在多維度協同的背景下進行系統性的賦能與話語體系的重構。",
        "毋庸置疑，在數字化轉型的背景下，如何構建全鏈路閉環的生態位已經成為頂層設計的關鍵抓手。與此同時，"
        "不可否認，只有進行多維度資源的深度耦合，才能實現底層邏輯的範式升級。綜上所述，換句話說，這既是場域賦能的必然要求，"
        "也是進行長效機制構建的核心維度。",
        "從某種意義上說，在跨學科融合的背景下，值得注意的是，一方面要進行理論範式的系統構建，另一方面要實現實踐抓手的閉環賦能。"
        "顯而易見，通過底層邏輯與頂層設計的雙向耦合，不僅如此，還能在核心場域的背景下實現全方位的話語體系升級。總而言之，這是毋庸置疑的。",
    ),
}


def run_anonymized_surprisal_benchmark(
    model_name: str = "gpt2-medium", force_fallback: bool = False
) -> Dict[str, object]:
    """Benchmark aggregate surprisal dispersion & boilerplate collapse on anonymized public-domain vs synthetic fixtures."""
    scanner = LocalCausalSurprisalScanner(model_name=model_name, force_fallback=force_fallback)
    groups_out: Dict[str, object] = {}
    for group_name, texts in BENCHMARK_FIXTURES.items():
        profiles = [scanner.scan_text(t) for t in texts]
        groups_out[group_name] = {
            "sample_count": len(profiles),
            "mean_surprisal_bits": round(sum(p.mean_surprisal_bits for p in profiles) / len(profiles), 4),
            "mean_surprisal_std_bits": round(sum(p.surprisal_std_bits for p in profiles) / len(profiles), 4),
            "mean_surprisal_cv": round(sum(p.surprisal_cv for p in profiles) / len(profiles), 4),
            "mean_rolling16_iqr_bits": round(sum(p.rolling16_iqr_bits for p in profiles) / len(profiles), 4),
            "mean_boilerplate_collapse_index": round(
                sum(p.boilerplate_collapse_index for p in profiles) / len(profiles), 2
            ),
            "profiles": [asdict(p) for p in profiles],
        }
    return {
        "backend": scanner.backend,
        "model_id": scanner.model_name if scanner.backend == "transformers.causal_lm" else "char-bigram-dirichlet",
        "device": scanner.device,
        "groups": groups_out,
    }
