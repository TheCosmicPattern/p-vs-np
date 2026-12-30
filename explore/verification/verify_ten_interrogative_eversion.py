#!/usr/bin/env python3
"""P6. Which reports identify the same assignment?

The one-in-three examples compare direct and complement-paired
intersection. The two-input gate examples compare two actions on
the same triples. Either class label together with a single bit
identifies the other label. Even both labels can leave a tie.

The four-clause example compares reports on each of 16 assignments.
Its ten question names describe particular maps in this example.
See the paper for the comparison with Reiter's transversals and
the references on interrogatives. The counts depend on the maps.

The final positive example has 14 affine and four other conjuncts.
The negative example keeps the affine core and uses two conflicting
conjuncts. The counts refer to the supplied representations.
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

    # The action above complements BOTH inputs at once. All generators commute.
    identity = tuple(range(16))
    def compose(p, q):
        return tuple(p[q[g]] for g in identity)
    assert all(compose(p,p) == identity for p in grp)
    # The input square allows either bit flip. Output polarity stays fixed.
    def flip_one(g):
        return sum(((g >> (i ^ 1)) & 1) << i for i in range(4))
    flip, swap = (tuple(fn(g) for g in identity) for fn in (flip_one, act_swap))
    assert compose(flip,swap) != compose(swap,flip)
    square = {identity}
    for _ in range(8):
        square |= {compose(a,b) for a in square for b in (flip,swap)}
    assert len(square) == 8
    def orbit(group, t):
        return {tuple(sorted(p[g] for g in t)) for p in group}
    def read(t):
        return min(orbit(grp,t)), min(orbit(square,t))
    cells = {}
    for t in two_triples:
        cells.setdefault(read(t), set()).add(t)
    assert sorted(map(len,cells.values())) == [2]*8+[4]*8+[8]*2
    assert sorted({min(orbit(square,t)):len(orbit(square,t)) for t in two_triples}.values()) == [4]*4+[8]*6
    base, left, right = map(read, [(1,2,4), (7,11,13), (1,2,8)])
    assert base[0] == left[0] and base[1] != left[1]
    assert base[1] == right[1] and base[0] != right[0]
    # Bipartite support. Single edges and four complete 2-by-2 rectangles.
    near = [{}, {}]
    for a,b in cells:
        near[0].setdefault(a,set()).add(b)
        near[1].setdefault(b,set()).add(a)
    assert all(sorted(map(len,n.values())) == [1]*2+[2]*8 for n in near)
    def bit(a,b):
        rows, cols = sorted(near[1][b]), sorted(near[0][a])
        assert len(rows) == len(cols)
        assert all((x,y) in cells for x in rows for y in cols)
        return rows.index(a) ^ cols.index(b)
    for t in two_triples:
        a,b = read(t)
        c = bit(a,b)
        assert [y for y in near[0][a] if bit(a,y)==c] == [b]
        assert [x for x in near[1][b] if bit(x,b)==c] == [a]
    assert max(map(len,cells.values())) == 8
    # Ambient defect at (10,11) differs from the restriction to x=1.
    f = lambda x: (x >> 1) & x & 1
    assert f(2^3)^f(2)^f(3)^f(0) == 1
    assert all((f(2^u^v)^f(2^u)^f(2^v)^f(2)) == 0 for u,v in product(range(2),repeat=2))
    assert _polarized_horn(0,[]) == {0} and _polarized_horn(1,[]) == set()
    # 3. Faithful 10-Role 3-SAT Scene + Explicit Variable/Clause Dual Packing + Law 4 (2.7d)
    clauses = [
        lambda a: a[0] or a[1] or a[2],
        lambda a: (1 - a[0]) or a[2] or a[3],
        lambda a: a[0] or (1 - a[1]) or (1 - a[3]),
        lambda a: (1 - a[1]) or (1 - a[2]) or a[3],
    ]
    role_codomains: Dict[str, int] = {
        "WHO": 16,     # assignment cover m in 0..15
        "WHAT": 5,     # satisfied-clause count in 0..4
        "WHEN": 5,     # first failing clause index in 0..3, or 4 if all pass
        "WHERE": 16,   # clause-violation support mask in 0..15
        "WHY": 5,      # failing-clause syndrome count in 0..4 (0 iff SAT)
        "HOW": 2,      # 3-CNF clause-conjunction evaluator in {0,1}
        "WHICH": 2,    # F_2 parity coset popcount(m) mod 2
        "WAY": 16,     # complement-duality partner m ^ 15
        "WITH": 4,     # coupled clause-pair incidence (cv0&cv1, cv2&cv3)
        "WHETHER": 2,  # global SAT closure target
    }
    reads: Dict[str, List[int]] = {q: [] for q in INTERROGATIVES_10}
    var_clause_names: Tuple[str, ...] = ("x0", "x1", "x2", "x3", "C0", "C1", "C2", "C3")
    vc_reads: Dict[str, List[int]] = {k: [] for k in var_clause_names}
    sat_vec: List[Fraction] = []
    for m in range(16):
        a = [(m >> i) & 1 for i in range(4)]
        cv = [int(bool(cl(a))) for cl in clauses]
        sv = int(all(cv))
        sat_cnt = sum(cv)
        first_fail = next((idx for idx, v in enumerate(cv) if v == 0), 4)
        viol_mask = sum(((1 - cv[idx]) << idx) for idx in range(4))
        sat_vec.append(Fraction(sv))
        reads["WHO"].append(m)
        reads["WHAT"].append(sat_cnt)
        reads["WHEN"].append(first_fail)
        reads["WHERE"].append(viol_mask)
        reads["WHY"].append(4 - sat_cnt)
        reads["HOW"].append(sv)
        reads["WHICH"].append(bin(m).count("1") & 1)
        reads["WAY"].append(m ^ 15)
        reads["WITH"].append((cv[0] & cv[1]) | ((cv[2] & cv[3]) << 1))
        reads["WHETHER"].append(sv)
        for i in range(4):
            vc_reads[f"x{i}"].append(a[i])
            vc_reads[f"C{i}"].append(cv[i])

    # Law 1 four-face balance across all 10 domain-authentic SAT role bindings
    for q in INTERROGATIVES_10:
        fib: Dict[int, int] = defaultdict(int)
        for v in reads[q]:
            fib[v] += 1
        merged = sum(c - 1 for c in fib.values())
        Y = role_codomains[q]
        missed = Y - len(fib)
        assert merged - missed == 16 - Y

    # Verify complement duality WAY is a fixed-point-free involution preserving WHO fiber size
    assert all(reads["WAY"][reads["WAY"][m]] == m and reads["WAY"][m] != m for m in range(16))

    # Verify faithful-role L1c target-without-source on WHY (syndrome = 0 iff SAT, multiple UNSAT states merge)
    why_fib: Dict[int, List[int]] = defaultdict(list)
    for i in range(16):
        why_fib[reads["WHY"][i]].append(i)
    assert all(len({reads["WHETHER"][i] for i in idxs}) == 1 for idxs in why_fib.values())
    assert max(len(idxs) for idxs in why_fib.values()) > 1

    # Explicit dual minimal packings: variables ('x0'..'x3') vs. clauses ('C0'..'C3')
    disag: Set[FrozenSet[int]] = set()
    for i in range(16):
        for j in range(i + 1, 16):
            if reads["WHETHER"][i] != reads["WHETHER"][j]:
                disag.add(
                    frozenset(
                        k for k, name in enumerate(var_clause_names)
                        if vc_reads[name][i] != vc_reads[name][j]
                    )
                )
    packs = [tuple(var_clause_names[k] for k in sorted(t)) for t in _minimal_transversals(disag)]
    assert ("x0", "x1", "x2", "x3") in packs
    assert ("C0", "C1", "C2", "C3") in packs
    assert min(len(p) for p in packs) == 4

    # L1c target-without-source on clause packing ('C0','C1','C2','C3')
    cfib: Dict[Tuple[int, ...], List[int]] = defaultdict(list)
    for i in range(16):
        cfib[(vc_reads["C0"][i], vc_reads["C1"][i], vc_reads["C2"][i], vc_reads["C3"][i])].append(i)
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

    # 4. Polarized Top-Level Conjunction Pinning & Affine-Rank Contraction (Theorem 7)
    # 24-variable verifier V = /\_{j=1}^{18} C_j:
    #   - 14 linearly independent F_2 affine equations (x_j ^ x_{j+1} ^ x_{j+10} = rhs_j, j=0..13)
    #   - 4 nonlinear clauses each with 1 interior AND gate:
    #       ((x_{14+t} ^ x_t) & (x_{18+t} ^ x_{t+1})) ^ x_{22 + (t % 2)} = target_t  (t=0..3)
    # Naive brute force: 2^24 = 16,777,216.
    # Naive Theorem 3 counting all 17 top-level conjunction AND gates: C_and = 4 + 17 = 21 -> 2^21 leaves.
    # Polarized top-conjunction pinning + affine-rank contraction:
    #   all 17 top-level conjunction AND gates cost 0 branches; r_aff = 14 reduces dim to 24-14 = 10;
    #   branching strictly on k_int = 4 interior AND gates visits <= 2^4 = 16 leaves!
    def _solve_f2_system(n_vars: int, eqs: Sequence[Tuple[int, int]]) -> Tuple[bool, int, int]:
        piv: Dict[int, Tuple[int, int]] = {}
        for mask, rhs in eqs:
            cur_m, cur_r = mask, rhs & 1
            for pc in sorted(piv):
                if (cur_m >> pc) & 1:
                    pm, pr = piv[pc]
                    cur_m ^= pm
                    cur_r ^= pr
            if cur_m == 0:
                if cur_r == 1:
                    return (False, 0, len(piv))
                continue
            lsb = (cur_m & -cur_m).bit_length() - 1
            piv[lsb] = (cur_m, cur_r)
        for pc in sorted(piv, reverse=True):
            pm, pr = piv[pc]
            for oc in list(piv):
                if oc != pc and ((piv[oc][0] >> pc) & 1):
                    om, orh = piv[oc]
                    piv[oc] = (om ^ pm, orh ^ pr)
        sol = 0
        for pc, (_, pr) in piv.items():
            if pr:
                sol |= 1 << pc
        return (True, sol, len(piv))

    def _contract_top_conjunction(
        n_vars: int,
        aff_eqs: Sequence[Tuple[int, int]],
        int_and_clauses: Sequence[Tuple[int, int, int, int]],
    ) -> Tuple[bool, int, int, int]:
        """Each int_and_clause is (u_mask, v_mask, z_lin_mask, target_bit) enforcing ((u&v) ^ z) = target."""
        ok, _, r_aff = _solve_f2_system(n_vars, aff_eqs)
        if not ok:
            return (False, 0, r_aff, 1)
        leaves = 0
        # Branch strictly on the k_int interior AND gates: u=0 (then z=target) vs u=1 (then v^z=target)
        def rec(idx: int, cur_eqs: List[Tuple[int, int]]) -> Tuple[bool, int]:
            nonlocal leaves
            if idx == len(int_and_clauses):
                leaves += 1
                sat_leaf, sol_leaf, _ = _solve_f2_system(n_vars, cur_eqs)
                return (sat_leaf, sol_leaf)
            u_m, v_m, z_m, tgt = int_and_clauses[idx]
            # Branch 0: u = 0 => u&v = 0 => z = tgt
            b0 = cur_eqs + [(u_m, 0), (z_m, tgt)]
            ok0, _s0, _ = _solve_f2_system(n_vars, b0)
            if ok0:
                found, sol = rec(idx + 1, b0)
                if found:
                    return (True, sol)
            # Branch 1: u = 1 => u&v = v => v ^ z = tgt
            b1 = cur_eqs + [(u_m, 1), (v_m ^ z_m, tgt)]
            ok1, _s1, _ = _solve_f2_system(n_vars, b1)
            if ok1:
                found, sol = rec(idx + 1, b1)
                if found:
                    return (True, sol)
            return (False, 0)

        found, sol = rec(0, list(aff_eqs))
        return (found, sol, r_aff, leaves)

    m_vars = 24
    aff_clauses = [((1 << j) | (1 << (j + 1)) | (1 << (j + 10)), j & 1) for j in range(14)]
    int_clauses_sat = [
        ((1 << (14 + t)) | (1 << t), (1 << (18 + t)) | (1 << (t + 1)), 1 << (22 + (t & 1)), t & 1)
        for t in range(4)
    ]
    sat_ok, sat_w, r_aff_val, sat_leaves = _contract_top_conjunction(m_vars, aff_clauses, int_clauses_sat)
    assert r_aff_val == 14
    assert sat_ok and 1 <= sat_leaves <= (1 << 4)
    # Direct verification of returned witness against all 18 clauses (14 affine + 4 nonlinear AND)
    for mask, rhs in aff_clauses:
        assert (bin(sat_w & mask).count("1") & 1) == rhs
    for u_m, v_m, z_m, tgt in int_clauses_sat:
        u_b = bin(sat_w & u_m).count("1") & 1
        v_b = bin(sat_w & v_m).count("1") & 1
        z_b = bin(sat_w & z_m).count("1") & 1
        assert ((u_b & v_b) ^ z_b) == tgt

    # UNSAT twin: use a pair of contradictory interior clauses on the same affine core
    # Require ((x14 & x18) ^ x22 = 0) AND (((x14 & x18) ^ x22) = 1)
    unsat_clauses = [
        ((1 << 14), (1 << 18), (1 << 22), 0),
        ((1 << 14), (1 << 18), (1 << 22), 1),
    ]
    unsat_ok, _, unsat_r, unsat_leaves = _contract_top_conjunction(m_vars, aff_clauses, unsat_clauses)
    assert unsat_r == 14 and (not unsat_ok) and unsat_leaves <= (1 << 2)

    print(
        f"P6 PASS: 1-in-3 SAT exponential Horn separation (3^k vs 4^k+1, 0 polarized hallucinations), "
        f"10-polarity 3-reader Boolean closure (0 closing pairs / 64 triples / 10 C2^3 and 10 D4 orbits, 18 joint cells, reversible one-bit transport), "
        f"faithful 10-role SAT scene + dual ('x0'..'x3')/('C0'..'C3') minimal packings (size 4, L1c), "
        f"Law-4 dist^2 = 3, and 24-bit 18-clause polarized top-conjunction contraction "
        f"(r_aff={r_aff_val}, k_int=4, SAT solved in {sat_leaves} <= 16 leaves vs 2^21 naive)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
