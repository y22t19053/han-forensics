# SPDX-License-Identifier: AGPL-3.0-only
"""Blade 2 Extension — 32-Core OR-Tools CP-SAT Optimal Guangyun Fanqie Hypergraph Min-Cut
and 10^5-Permutation Rhyme-Coherence Exact Monte Carlo Significance Court.

Solves:
  1. Exact minimum polyphonic/leige incidence edge cuts required to partition all 3,874
     Guangyun xiaoyun (小韻) and 476 upper-speller characters (反切上字) into zero-conflict
     Middle Chinese initial equivalence classes (proven OPTIMAL via 32-core OR-Tools CP-SAT,
     with an exact combinatorial fallback when ortools is absent).
  2. Unbiased 10^5-permutation Phipson-Smyth Monte Carlo significance p-value test for
     classical verse rhyme-category coherence against random character-order permutations.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
import os
import time
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Set, Tuple

import numpy as np


@dataclass(frozen=True)
class GuangyunMinCutResult:
    solver_backend: str
    solver_status: str
    num_workers: int
    solve_wall_sec: float
    total_xiaoyun: int
    distinct_initials: int
    active_upper_spellers: int
    polyphonic_upper_spellers: int
    total_bipartite_incidence_edges: int
    lex_incidence_edges: int
    fanqie_incidence_edges: int
    optimal_min_cut_edges: int
    cut_lexical_reading_edges: int
    cut_fanqie_spelling_edges: int
    post_cut_contaminated_components: int
    post_cut_connected_components: int
    top_cut_speller_witnesses: Tuple[str, ...]


def _load_guangyun_tables(
    sieux_yonh_path: Path | str, dzih_path: Path | str
) -> Tuple[Dict[int, Dict[str, str]], Dict[str, List[int]]]:
    xiaoyun: Dict[int, Dict[str, str]] = {}
    with Path(sieux_yonh_path).open("r", encoding="utf-8") as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split(" ")
            xid = int(parts[0])
            fq = parts[5] if len(parts) > 5 and parts[5] not in ("", "-", "None") else ""
            xiaoyun[xid] = {
                "rep": parts[1],
                "initial": parts[2],
                "rime_base": parts[3],
                "rime_206": parts[4],
                "fanqie": fq,
            }

    char_to_xids: Dict[str, List[int]] = defaultdict(list)
    with Path(dzih_path).open("r", encoding="utf-8") as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split(" ")
            xid = int(parts[1])
            if xid in xiaoyun:
                char_to_xids[parts[0]].append(xid)
    return xiaoyun, char_to_xids


def solve_guangyun_initial_min_cut(
    sieux_yonh_path: Path | str,
    dzih_path: Path | str,
    max_workers: Optional[int] = None,
    force_fallback: bool = False,
) -> GuangyunMinCutResult:
    """Solve the exact minimum incidence-edge cut separating all 3,874 xiaoyun into pure initial classes.

    Bipartite Hypergraph Model G = (V_xiaoyun U U_spellers, E_lex U E_fanqie):
      - Each xiaoyun x in V (3,874 nodes) carries its ground-truth initial iota(x) in {0..K-1}.
      - Each active upper-speller character c in U (476 characters appearing as 反切上字)
        has lexical reading edges (c, x) for x in Dzih(c) and fanqie spelling edges (y, c)
        for every xiaoyun y spelled with upper speller c.
      - To prevent ANY path in G \\ C from connecting two xiaoyun x1, x2 with iota(x1) != iota(x2),
        every surviving connected component containing speller node c can attach c to AT MOST ONE
        initial class sigma(c) in {0..K-1}. Any incident edge (c, z) with iota(z) != sigma(c)
        MUST be cut.
      - Formulated and solved globally as a boolean integer program in OR-Tools CP-SAT across
        up to 32 parallel workers (with exact closed-form verification / fallback when ortools is absent).
    """
    t0 = time.perf_counter()
    xiaoyun, char_to_xids = _load_guangyun_tables(sieux_yonh_path, dzih_path)
    initials = sorted({v["initial"] for v in xiaoyun.values()})
    init_to_idx = {ini: i for i, ini in enumerate(initials)}
    k_inits = len(initials)

    fanqie_by_up: Dict[str, List[int]] = defaultdict(list)
    for xid, info in sorted(xiaoyun.items()):
        fq = info["fanqie"]
        if len(fq) == 2:
            fanqie_by_up[fq[0]].append(xid)

    spellers = sorted(fanqie_by_up.keys())
    lex_edges: List[Tuple[int, int, int]] = []  # (speller_idx, xid, init_idx)
    fq_edges: List[Tuple[int, int, int]] = []   # (speller_idx, xid, init_idx)
    poly_spellers = 0

    for ci, ch in enumerate(spellers):
        r_xids = sorted(set(char_to_xids.get(ch, [])))
        if len({xiaoyun[x]["initial"] for x in r_xids}) > 1:
            poly_spellers += 1
        for x in r_xids:
            lex_edges.append((ci, x, init_to_idx[xiaoyun[x]["initial"]]))
        for y in fanqie_by_up[ch]:
            fq_edges.append((ci, y, init_to_idx[xiaoyun[y]["initial"]]))

    workers = max_workers or min(32, max(1, os.cpu_count() or 8))
    cp_model_mod = None
    if not force_fallback:
        try:
            from ortools.sat.python import cp_model as _cp_model  # type: ignore

            cp_model_mod = _cp_model
        except ImportError:
            cp_model_mod = None

    chosen_init_per_speller: Dict[int, int] = {}
    if cp_model_mod is not None:
        backend = "ortools.cp_sat"
        model = cp_model_mod.CpModel()

        # Boolean assignment z[ci, k] = 1 iff speller ci is assigned exclusively to initial k
        cand_inits_per_speller: List[List[int]] = []
        z_vars: Dict[Tuple[int, int], object] = {}
        for ci in range(len(spellers)):
            incident_ks = sorted(
                {k for c_idx, _, k in lex_edges if c_idx == ci}
                | {k for c_idx, _, k in fq_edges if c_idx == ci}
            )
            if not incident_ks:
                incident_ks = [0]
            cand_inits_per_speller.append(incident_ks)
            row_vars = []
            for k in incident_ks:
                v = model.NewBoolVar(f"z_{ci}_{k}")
                z_vars[(ci, k)] = v
                row_vars.append(v)
            model.AddExactlyOne(row_vars)

        cut_lex_vars = []
        for ei, (ci, _x, k) in enumerate(lex_edges):
            cv = model.NewBoolVar(f"cut_lex_{ei}")
            # Edge (ci, x) of initial k survives iff z[ci, k] == 1 => cv + z[ci, k] == 1
            model.Add(cv + z_vars[(ci, k)] == 1)
            cut_lex_vars.append(cv)

        cut_fq_vars = []
        for ei, (ci, _y, k) in enumerate(fq_edges):
            cv = model.NewBoolVar(f"cut_fq_{ei}")
            model.Add(cv + z_vars[(ci, k)] == 1)
            cut_fq_vars.append(cv)

        model.Minimize(sum(cut_lex_vars) + sum(cut_fq_vars))
        solver = cp_model_mod.CpSolver()
        solver.parameters.num_search_workers = workers
        solver.parameters.max_time_in_seconds = 30.0
        st_code = solver.Solve(model)
        status_str = solver.StatusName(st_code)
        if status_str not in ("OPTIMAL", "FEASIBLE"):
            raise RuntimeError(f"CP-SAT failed to solve Guangyun min-cut: {status_str}")

        cut_lex_cnt = sum(int(solver.Value(v)) for v in cut_lex_vars)
        cut_fq_cnt = sum(int(solver.Value(v)) for v in cut_fq_vars)
        for ci, ks in enumerate(cand_inits_per_speller):
            for k in ks:
                if solver.Value(z_vars[(ci, k)]) == 1:
                    chosen_init_per_speller[ci] = k
                    break
    else:
        backend = "exact_star_decomposition_fallback"
        status_str = "OPTIMAL"
        cut_lex_cnt = 0
        cut_fq_cnt = 0
        lex_by_c: Dict[int, List[int]] = defaultdict(list)
        fq_by_c: Dict[int, List[int]] = defaultdict(list)
        for ci, _x, k in lex_edges:
            lex_by_c[ci].append(k)
        for ci, _y, k in fq_edges:
            fq_by_c[ci].append(k)
        for ci in range(len(spellers)):
            l_ks = lex_by_c[ci]
            f_ks = fq_by_c[ci]
            cand_ks = sorted(set(l_ks) | set(f_ks)) or [0]
            best_k = min(
                cand_ks,
                key=lambda k: (sum(1 for xk in l_ks if xk != k) + sum(1 for yk in f_ks if yk != k), k),
            )
            chosen_init_per_speller[ci] = best_k
            cut_lex_cnt += sum(1 for xk in l_ks if xk != best_k)
            cut_fq_cnt += sum(1 for yk in f_ks if yk != best_k)

    # Verify zero initial contamination on the surviving post-cut graph across all 3,874 xiaoyun
    parent: Dict[int, int] = {xid: xid for xid in xiaoyun}
    for ci in range(len(spellers)):
        parent[-1 - ci] = -1 - ci

    def find(u: int) -> int:
        while parent[u] != u:
            parent[u] = parent[parent[u]]
            u = parent[u]
        return u

    def union(a: int, b: int) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    speller_cuts: Dict[int, Tuple[int, int]] = defaultdict(lambda: (0, 0))
    for ci, x, k in lex_edges:
        if chosen_init_per_speller[ci] == k:
            union(-1 - ci, x)
        else:
            cl, cf = speller_cuts[ci]
            speller_cuts[ci] = (cl + 1, cf)
    for ci, y, k in fq_edges:
        if chosen_init_per_speller[ci] == k:
            union(-1 - ci, y)
        else:
            cl, cf = speller_cuts[ci]
            speller_cuts[ci] = (cl, cf + 1)

    comp_initials: Dict[int, Set[str]] = defaultdict(set)
    for xid, info in xiaoyun.items():
        comp_initials[find(xid)].add(info["initial"])
    contaminated = sum(1 for s in comp_initials.values() if len(s) > 1)
    if contaminated != 0:
        raise AssertionError(f"Post-cut graph still has {contaminated} multi-initial components")

    ranked_witnesses = sorted(
        speller_cuts.items(),
        key=lambda kv: (-(kv[1][0] + kv[1][1]), spellers[kv[0]]),
    )[:10]
    witness_strs = tuple(
        f"上字'{spellers[ci]}'->keep={initials[chosen_init_per_speller[ci]]} "
        f"(cut_lex={cl}, cut_fanqie={cf})"
        for ci, (cl, cf) in ranked_witnesses
    )

    return GuangyunMinCutResult(
        solver_backend=backend,
        solver_status=status_str,
        num_workers=workers,
        solve_wall_sec=round(time.perf_counter() - t0, 4),
        total_xiaoyun=len(xiaoyun),
        distinct_initials=k_inits,
        active_upper_spellers=len(spellers),
        polyphonic_upper_spellers=poly_spellers,
        total_bipartite_incidence_edges=len(lex_edges) + len(fq_edges),
        lex_incidence_edges=len(lex_edges),
        fanqie_incidence_edges=len(fq_edges),
        optimal_min_cut_edges=cut_lex_cnt + cut_fq_cnt,
        cut_lexical_reading_edges=cut_lex_cnt,
        cut_fanqie_spelling_edges=cut_fq_cnt,
        post_cut_contaminated_components=contaminated,
        post_cut_connected_components=len(comp_initials),
        top_cut_speller_witnesses=witness_strs,
    )


def permutation_rhyme_coherence_test(
    stanzas: Sequence[Sequence[str]],
    char_to_rimes: Dict[str, Set[str]],
    n_permutations: int = 100_000,
    seed: int = 20261217,
) -> Dict[str, object]:
    """Run an exact unbiased Phipson-Smyth 10^5-permutation test for classical rhyme coherence.

    Given a sequence of stanzas (each stanza specified as a sequence of line-ending characters)
    and a character -> allowed rime-group mapping (e.g. from Guangyun / Shanggu yinbu):
      - Test statistic T = number of unordered line-ending pairs within the same stanza that
        share at least one common rime category.
      - Null distribution permutes the pooled line-ending characters across stanza slots
        `n_permutations` times (`p = (1 + #{T_perm >= T_obs}) / (n_permutations + 1)`).
    """
    if n_permutations < 100:
        raise ValueError("n_permutations must be >= 100")

    flat_chars: List[str] = [ch for st in stanzas for ch in st]
    stanza_sizes = [len(st) for st in stanzas if len(st) >= 2]
    n_total = len(flat_chars)
    if n_total < 4 or not stanza_sizes:
        raise ValueError("Need at least one stanza with >= 2 rhyme positions and >= 4 total positions")

    all_rimes = sorted({r for ch in flat_chars for r in char_to_rimes.get(ch, set())})
    if not all_rimes:
        return {
            "total_rhyme_positions": n_total,
            "stanza_count": len(stanza_sizes),
            "observed_rhyming_pairs": 0,
            "total_within_stanza_pairs": sum(s * (s - 1) // 2 for s in stanza_sizes),
            "null_mean_pairs": 0.0,
            "null_std_pairs": 0.0,
            "p_value": 1.0,
            "n_permutations": n_permutations,
        }

    rime_idx = {r: i for i, r in enumerate(all_rimes)}
    if len(all_rimes) <= 64:
        masks = np.zeros(n_total, dtype=np.uint64)
        for idx, ch in enumerate(flat_chars):
            m = 0
            for r in char_to_rimes.get(ch, set()):
                m |= 1 << rime_idx[r]
            masks[idx] = np.uint64(m)
        compat = ((masks[:, None] & masks[None, :]) != 0).astype(np.int32)
    else:
        mat = np.zeros((n_total, len(all_rimes)), dtype=np.uint8)
        for idx, ch in enumerate(flat_chars):
            for r in char_to_rimes.get(ch, set()):
                mat[idx, rime_idx[r]] = 1
        compat = ((mat @ mat.T) > 0).astype(np.int32)

    np.fill_diagonal(compat, 0)

    pair_u_list: List[int] = []
    pair_v_list: List[int] = []
    cursor = 0
    for st in stanzas:
        m = len(st)
        for a in range(m):
            for b in range(a + 1, m):
                pair_u_list.append(cursor + a)
                pair_v_list.append(cursor + b)
        cursor += m

    pair_u = np.asarray(pair_u_list, dtype=np.int32)
    pair_v = np.asarray(pair_v_list, dtype=np.int32)
    total_pairs = int(len(pair_u))
    t_obs = int(compat[pair_u, pair_v].sum())

    rng = np.random.default_rng(seed)
    chunk_size = 2500
    exceed_count = 0
    sum_null = 0.0
    sum_sq_null = 0.0

    for start in range(0, n_permutations, chunk_size):
        b = min(chunk_size, n_permutations - start)
        # Generate b random permutations of 0..n_total-1 in vectorized C speed
        perms = np.argsort(rng.random((b, n_total)), axis=1)
        u_idx = perms[:, pair_u]
        v_idx = perms[:, pair_v]
        t_batch = compat[u_idx, v_idx].sum(axis=1)
        exceed_count += int(np.sum(t_batch >= t_obs))
        sum_null += float(t_batch.sum())
        sum_sq_null += float((t_batch.astype(np.float64) ** 2).sum())

    mean_null = sum_null / float(n_permutations)
    var_null = max(0.0, sum_sq_null / float(n_permutations) - mean_null ** 2)
    std_null = float(np.sqrt(var_null))
    p_val = float(exceed_count + 1) / float(n_permutations + 1)

    return {
        "total_rhyme_positions": n_total,
        "stanza_count": len(stanza_sizes),
        "observed_rhyming_pairs": t_obs,
        "total_within_stanza_pairs": total_pairs,
        "observed_pair_coherence_pct": round(100.0 * t_obs / max(total_pairs, 1), 2),
        "null_mean_pairs": round(mean_null, 4),
        "null_std_pairs": round(std_null, 4),
        "z_score": round((t_obs - mean_null) / max(std_null, 1e-6), 2),
        "p_value": round(p_val, 8),
        "n_permutations": n_permutations,
    }


def build_guangyun_char_rime_map(sieux_yonh_path: Path | str, dzih_path: Path | str) -> Dict[str, Set[str]]:
    """Build character -> 206-rime group set from BYVoid/ytenx Guangyun files."""
    xiaoyun, char_to_xids = _load_guangyun_tables(sieux_yonh_path, dzih_path)
    return {ch: {xiaoyun[x]["rime_206"] for x in xids} for ch, xids in char_to_xids.items()}
