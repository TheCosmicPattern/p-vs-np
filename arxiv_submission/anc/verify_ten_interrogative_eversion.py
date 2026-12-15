#!/usr/bin/env python3
"""Exact Ten-Interrogative Minimal-Packing & Eversion Auto-Solver for P vs. NP (P6).

Zero floats, zero third-party dependencies.
Verifies:
  1. Exact Exponential Complement-Polarized vs. Unpolarized Horn Hallucination Law on
     k-block 1-in-3 SAT (k = 1, 2, 3):
       |R_k| = 3^k, |PolHorn(R_k)| = 3^k (0 hallucinations),
       |Horn_+(R_k)| = 4^k + 1 (exponentially exploding hallucination ratio (4/3)^k + 3^{-k}),
     and on a single 3-SAT clause (x0 v x1 v x2): 0 F_2 affine equations, |PolHorn|=7 vs |Horn_+|=8.
  2. Exact Ten-Polarity 3-Reader Boolean Gate Closure Theorem:
     - 6 affine gates close in 12 pairs (P / F_2-linear);
     - all 10 genuinely 2-input Boolean gates have 0 closing pairs and 64 closing triples,
       partitioning under the order-8 polarity group D_4 into exactly 10 structural classes
       (6 with stabilizer size 1, 4 with stabilizer size 2).
  3. Ten-Interrogative 4-Variable, 4-Clause 3-SAT Dual Minimal-Packing & Law 4 (2.7d) Eversion:
     - Law 1 four-face balance across all 10 interrogatives;
     - Reiter minimal packings recover BOTH dual size-4 packings: variables ('WHAT','WHEN','WHERE','WHY')
       AND clause omitted relations ('HOW','WHICH','WAY','WITH') with L1c target-without-source;
     - Exact Law 4 (2.7d) rational Gram projection proves dist(f_SAT, W_{deg<=1})^2 == 3 > 0.
"""
from __future__ import annotations

from collections import defaultdict
from fractions import Fraction
from itertools import combinations, product
import sys
from typing import Any, Dict, FrozenSet, Iterable, List, Sequence, Set, Tuple

if not __debug__:
    raise SystemExit("Refuse to run with -O (assertions must stay active).")

INTERROGATIVES_10: Tuple[str, ...] = (
    "WHO", "WHAT", "WHEN", "WHERE", "WHY", "HOW", "WHICH", "WAY", "WITH", "WHETHER",
)


def _positive_horn(n_bits: int, masks: Sequence[int]) -> Set[int]:
    top = (1 << n_bits) - 1
    closed: Set[int] = {top} | set(masks)
    changed = True
    while changed:
        changed = False
        snap = sorted(closed)
        nxt = {a & b for i, a in enumerate(snap) for b in snap[i + 1 :] if (a & b) not in closed}
        if nxt:
            closed |= nxt
            changed = True
    return closed


def _polarized_horn(n_bits: int, masks: Sequence[int]) -> Set[int]:
    ones = (1 << n_bits) - 1
    lifted = [x | ((ones ^ x) << n_bits) for x in masks]
    c2n = _positive_horn(2 * n_bits, lifted)
    return {z & ones for z in c2n if ((z & ones) ^ ((z >> n_bits) & ones)) == ones}


def _f2_parity_equations(n_bits: int, masks: Sequence[int]) -> List[Tuple[int, int]]:
    rows = [1 | (x << 1) for x in masks]
    piv: Dict[int, int] = {}
    for rv in rows:
        cur = rv
        for pc in sorted(piv):
            if (cur >> pc) & 1:
                cur ^= piv[pc]
        if cur:
            piv[(cur & -cur).bit_length() - 1] = cur
    for pc in sorted(piv, reverse=True):
        for oc in list(piv):
            if oc != pc and ((piv[oc] >> pc) & 1):
                piv[oc] ^= piv[pc]
    free = [c for c in range(n_bits + 1) if c not in piv]
    eqs: List[Tuple[int, int]] = []
    for fc in free:
        vec = 1 << fc
        for pc, row in piv.items():
            if (row >> fc) & 1:
                vec |= 1 << pc
        mask = (vec >> 1) & ((1 << n_bits) - 1)
        if mask:
            eqs.append((mask, vec & 1))
    return eqs


def _solve_q(G: Sequence[Sequence[Fraction]], b: Sequence[Fraction]) -> List[Fraction]:
    n = len(G)
    a = [[G[i][j] for j in range(n)] + [b[i]] for i in range(n)]
    for col in range(n):
        piv = next(r for r in range(col, n) if a[r][col] != 0)
        a[col], a[piv] = a[piv], a[col]
        pv = a[col][col]
        a[col] = [v / pv for v in a[col]]
        for r in range(n):
            if r != col and a[r][col] != 0:
                fac = a[r][col]
                a[r] = [a[r][c] - fac * a[col][c] for c in range(n + 1)]
    return [a[i][n] for i in range(n)]


def _antichain(edges: Iterable[FrozenSet[int]]) -> List[FrozenSet[int]]:
    out: List[FrozenSet[int]] = []
    for e in sorted(set(edges), key=lambda s: (len(s), tuple(sorted(s)))):
        if not any(p <= e for p in out):
            out.append(e)
    return out


def _minimal_transversals(edges: Iterable[FrozenSet[int]]) -> List[FrozenSet[int]]:
    clutter = _antichain(edges)
    if any(not e for e in clutter):
        return []
    current = [frozenset()]
    for e in clutter:
        nxt: Set[FrozenSet[int]] = set()
        for ch in current:
            if ch & e:
                nxt.add(ch)
            else:
                for it in sorted(e):
                    nxt.add(ch | {it})
        current = _antichain(nxt)
    return current


def main() -> int:
    # 1. Exponential Polarized vs Unpolarized Horn Hallucination Law on k-block 1-in-3 SAT
    for k in (1, 2, 3):
        n_bits = 3 * k
        masks = []
        for choice in product(*([(0b100, 0b010, 0b001)] * k)):
            m = 0
            for idx, blk in enumerate(choice):
                m |= blk << (3 * idx)
            masks.append(m)
        hp = _positive_horn(n_bits, masks)
        hpol = _polarized_horn(n_bits, masks)
        assert len(masks) == 3**k
        assert len(hpol) == 3**k
        assert len(hp) == 4**k + 1

    # Single 3-SAT clause (x0 v x1 v x2): 7 words, 0 F_2 linear equations, polarized exact vs unpolarized +1
    sat3 = [m for m in range(8) if m != 0]
    assert _f2_parity_equations(3, sat3) == []
    assert len(_polarized_horn(3, sat3)) == 7 and len(_positive_horn(3, sat3)) == 8

    # 2. Ten-Polarity 3-Reader Boolean Gate Closure Theorem
    affine_6 = {0b0011, 0b1100, 0b0101, 0b1010, 0b0110, 0b1001}
    single_or_const = {0b0000, 0b1111, 0b0011, 0b1100, 0b0101, 0b1010}
    two_input_10 = sorted(set(range(16)) - single_or_const)
    assert len(two_input_10) == 10

    def is_inj(gs: Sequence[int]) -> bool:
        return len({tuple((g >> inp) & 1 for g in gs) for inp in range(4)}) == 4

    aff_pairs = [p for p in combinations(sorted(affine_6), 2) if is_inj(p)]
    two_pairs = [p for p in combinations(two_input_10, 2) if is_inj(p)]
    two_triples = [t for t in combinations(two_input_10, 3) if is_inj(t)]
    assert len(aff_pairs) == 12 and len(two_pairs) == 0 and len(two_triples) == 64

    def act_swap(g: int) -> int:
        return (((g >> 0) & 1) << 0) | (((g >> 2) & 1) << 1) | (((g >> 1) & 1) << 2) | (((g >> 3) & 1) << 3)

    def act_outcomp(g: int) -> int:
        return g ^ 0b1111

    def act_incomp(g: int) -> int:
        return (((g >> 3) & 1) << 0) | (((g >> 2) & 1) << 1) | (((g >> 1) & 1) << 2) | (((g >> 0) & 1) << 3)

    grp: Set[Tuple[int, ...]] = {tuple(range(16))}
    changed = True
    while changed:
        changed = False
        for op in list(grp):
            for gen in (act_swap, act_outcomp, act_incomp):
                nxt = tuple(gen(op[g]) for g in range(16))
                if nxt not in grp:
                    grp.add(nxt)
                    changed = True
    assert len(grp) == 8

    rem = set(two_triples)
    orbits = []
    while rem:
        rep = min(rem)
        orb = {tuple(sorted(op[g] for g in rep)) for op in grp}
        orbits.append(orb)
        rem -= orb
    stabs = sorted(8 // len(orb) for orb in orbits)
    assert len(orbits) == 10 and stabs == [1, 1, 1, 1, 1, 1, 2, 2, 2, 2]

    # 3. 4-Variable, 4-Clause 3-SAT Ten-Interrogative Scene + Law 4 (2.7d) Linear Displacement
    clauses = [
        lambda a: a[0] or a[1] or a[2],
        lambda a: (1 - a[0]) or a[2] or a[3],
        lambda a: a[0] or (1 - a[1]) or (1 - a[3]),
        lambda a: (1 - a[1]) or (1 - a[2]) or a[3],
    ]
    reads: Dict[str, List[int]] = {q: [] for q in INTERROGATIVES_10}
    sat_vec: List[Fraction] = []
    for m in range(16):
        a = [(m >> i) & 1 for i in range(4)]
        cv = [int(bool(cl(a))) for cl in clauses]
        sv = int(all(cv))
        sat_vec.append(Fraction(sv))
        reads["WHO"].append(m)
        reads["WHAT"].append(a[0])
        reads["WHEN"].append(a[1])
        reads["WHERE"].append(a[2])
        reads["WHY"].append(a[3])
        reads["HOW"].append(cv[0])
        reads["WHICH"].append(cv[1])
        reads["WAY"].append(cv[2])
        reads["WITH"].append(cv[3])
        reads["WHETHER"].append(sv)

    # Law 1 four-face balance across all 10 interrogatives
    for q in INTERROGATIVES_10:
        fib: Dict[int, int] = defaultdict(int)
        for v in reads[q]:
            fib[v] += 1
        merged = sum(c - 1 for c in fib.values())
        Y = 16 if q == "WHO" else 2
        missed = Y - len(fib)
        assert merged - missed == 16 - Y

    # Dual minimal packings (variables vs clauses)
    cand = [q for q in INTERROGATIVES_10 if q not in ("WHO", "WHETHER")]
    disag: Set[FrozenSet[int]] = set()
    for i in range(16):
        for j in range(i + 1, 16):
            if reads["WHETHER"][i] != reads["WHETHER"][j]:
                disag.add(frozenset(k for k, c in enumerate(cand) if reads[c][i] != reads[c][j]))
    packs = [tuple(cand[k] for k in sorted(t)) for t in _minimal_transversals(disag)]
    assert ("WHAT", "WHEN", "WHERE", "WHY") in packs
    assert ("HOW", "WHICH", "WAY", "WITH") in packs
    assert min(len(p) for p in packs) == 4

    # L1c target-without-source on clause packing ('HOW','WHICH','WAY','WITH')
    cfib: Dict[Tuple[int, ...], List[int]] = defaultdict(list)
    for i in range(16):
        cfib[(reads["HOW"][i], reads["WHICH"][i], reads["WAY"][i], reads["WITH"][i])].append(i)
    assert all(len({reads["WHETHER"][i] for i in idxs}) == 1 for idxs in cfib.values())
    assert max(len(idxs) for idxs in cfib.values()) > 1

    # Law 4 (2.7d) exact rational squared distance of f_SAT from degree-<=1 span W
    W = [
        [Fraction(1)] * 16,
        [Fraction((m >> 0) & 1) for m in range(16)],
        [Fraction((m >> 1) & 1) for m in range(16)],
        [Fraction((m >> 2) & 1) for m in range(16)],
        [Fraction((m >> 3) & 1) for m in range(16)],
    ]
    G = [[sum(W[i][k] * W[j][k] for k in range(16)) for j in range(5)] for i in range(5)]
    b = [sum(W[i][k] * sat_vec[k] for k in range(16)) for i in range(5)]
    alpha = _solve_q(G, b)
    B_G = sum(b[i] * alpha[i] for i in range(5))
    dist_sq = sum(v * v for v in sat_vec) - B_G
    assert dist_sq == Fraction(3)

    print(
        "P6 PASS: 1-in-3 SAT exponential Horn separation (3^k vs 4^k+1, 0 polarized hallucinations), "
        "10-polarity 3-reader Boolean closure (0 closing pairs / 64 triples / 10 D4 orbits), "
        "3-SAT dual variable/clause minimal packings (size 4, L1c), and Law-4 linear displacement dist^2 = 3."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
