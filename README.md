# P versus NP — Boolean Circuits, Multiplicative Complexity & Witness Contraction

**A dense 20-variable Boolean circuit (`1,048,576` witness assignments) with `6` `AND` gates and unlimited `XOR`/`NOT` gates solves deterministically in at most `64` affine branches.** Free `XOR` and `NOT` gates preserve affine structure; only the nonlinear gates control the branching budget. This repository pairs pure-`Init` Lean 4 proofs, Z3 SMT cross-checks, and an `amsart` manuscript covering exact affine-collapse bounds, polar-rank `AND` complexity, and complement-polarized zero-hallucination Horn closure — while keeping uniform polynomial/superpolynomial bounds explicitly isolated in [`OPEN_STATEMENTS.md`](OPEN_STATEMENTS.md).

## Headline Findings

Every theorem below is verified by Lean 4 and/or Z3 SMT (`./verify_all.sh`); uniform complexity bounds (`P` vs. `NP`) remain explicitly open.

| Finding | Bottom-Line Result | Verification | Source |
|---|---|---|---|
| **Exponential Witness Contraction (`Thm 3`)** | Deterministic $\mathbb{F}_2$ Gaussian witness-fold decides circuit-SAT in $O(2^{\min(m, C_\wedge(V))}\operatorname{poly}(\lvert V\rvert))$ — collapsing a dense 20-variable circuit (**`1,048,576` assignments**) with `6` `AND` gates into **`≤ 64` affine branches** (refined further by top-conjunction pinning to $O(2^{\min(m-r_{\mathrm{aff}}, k_{\mathrm{int}})})$). | Lean 4 (`and_branch_leaf_bound`, `affine_rank_contraction_exponent_le`) + Z3 `P3, P6` | [`examples/worked_run.py`](examples/worked_run.py) · [`arxiv_submission/Boolean_Residual.tex`](arxiv_submission/Boolean_Residual.tex) |
| **Exact Quadratic `AND` Complexity (`Thm 2`)** | For **every** quadratic Boolean function — even allowing arbitrary higher-degree intermediate gates — **half the alternating polar rank equals the exact `AND` complexity**, and every $k$-`AND` DAG partitions $\mathbb{F}_2^n$ into $\le 2^k$ affine cells with $\mathcal{K}_f \equiv 0$. | Lean 4 (`law2_and_exact_polar`, `law2_and_hyperplane_collapse`) + `P2` | [`SCENE.md`](SCENE.md#close-the-entire-quadratic-scene-exact-and-complexity-from-polar-rank) |
| **Zero-Hallucination Polarized Horn (`Thm 6`)** | Complement-polarized Horn lifting eliminates false intersections (`3^k` vs. `4^k + 1`), pairs a faithful 10-role SAT scene with exact accepted-cell counts & independent-prior probabilities, and proves 3-tier curvature dissolution ($\Delta^2, \Delta^3$, $t$-blind $2^{t+1}$ floor, $D_3$ vs. $A_5$). | Lean 4 (`polarized_horn_zero_hallucination`, `tier3_clause_diff3_nonzero`) + `P5, P6` | [`SCENE.md`](SCENE.md#retain-the-simultaneous-accepted-witnesses-in-an-affine-contraction) · [`lean/BooleanKernel/IncidenceAndCollapse.lean`](lean/BooleanKernel/IncidenceAndCollapse.lean) |
| **Explicit 3-Barrier Audit (`Prop 4`)** | Shared-DAG semantic-potential telescoping $\lvert C_n\rvert \ge L(n)/B(n) - O(r)$ is explicitly audited against Relativization (BGS), Natural Proofs (RR), and Algebrization (AW) with the open separation barrier isolated. | Lean 4 (`gate_budget_telescope`) + `P4` | [`OPEN_STATEMENTS.md`](OPEN_STATEMENTS.md) · [`FOR_REVIEWERS.md`](FOR_REVIEWERS.md) |

The mathematical result is an exact affine-partition bound and deterministic circuit-SAT algorithm exponential in the smaller of witness dimension and multiplicative complexity. For every quadratic Boolean function, [half the alternating polar rank is the exact AND complexity](SCENE.md#close-the-entire-quadratic-scene-exact-and-complexity-from-polar-rank), even with higher-degree intermediate gates. Accepted affine cells also admit [exact joint counts and independent-prior probabilities](SCENE.md#retain-the-simultaneous-accepted-witnesses-in-an-affine-contraction) through their actual constraint ranks and free dimensions. The general polynomial-time or superpolynomial-lower-bound question remains open. The example separates the size of the represented scene from the number of relations needed to decide this instance.

[Work a small example](examples/worked_run.py) · [Paper](arxiv_submission/Boolean_Residual.tex) · [Review, corrections and reports](FOR_REVIEWERS.md) · [Open statements](OPEN_STATEMENTS.md)

Verify: `./verify_all.sh` (Lean 4, Z3 and exact binary arithmetic, manifest, PDF and theorem ledger).

<a id="1-the-four-pillars"></a>

## 1. Results and examples

1. **Lossless incidence split, origin coboundary & additive gauge (`Theorem 1`):** $\Phi_\epsilon(f) = (N_\epsilon(f), J_r(f))$ is a complexity-preserving bijection (`C(N_0(f)) <= c C(f) + O(r)`), empty-product origin $e_1(0) = 1$ shifts $e_0(0) = 0$ by the exact coboundary $\mathbf{1}_{\{s=0\}}$, and the additive section $\ell(s) = \sum_{i\in s} x_i$ annihilates all linear defects in $O(r)$ gates.
2. **Law-2 multiplicative-complexity affine-collapse bound (`Theorem 2`):** Any shared circuit DAG with $k$ `AND` gates (unlimited `XOR`/`NOT` gates and fanout!) partitions $\mathbb{F}_2^n$ into at most $2^k$ affine subspaces of codimension $\le k$ on every one of which $\mathcal{K}_f \equiv 0$, yielding $C_\wedge(f) \ge \max(\operatorname{ac}(f), \lceil\log_2 \chi_{\mathrm{aff}}(f)\rceil)$ (exact on `PARITY_n` $= 0$ and bent symplectic quadratic forms $= n/2$).
3. **Deterministic `AND`-gate witness-fold contraction (`Theorem 3`):** Decides $\mathrm{SAT}(x) = 1 + \prod_{w\in\mathbb{F}_2^m}(1 + V(x,w))$ (returning an explicit witness or certifying UNSAT) in deterministic time $O(2^{\min(m, C_\wedge(V))}\operatorname{poly}(|V|))$ via $\mathbb{F}_2$ Gaussian elimination — solving dense 20-variable circuits (`1,048,576` witness leaves) with `6` `AND` gates in `<= 64` leaves (cross-checked against Z3 SMT).
4. **Semantic-potential telescoping & three-barrier audit (`Proposition 4`):** Exact DAG telescoping $|C_n| \ge L(n)/B(n) - O(r)$ audited explicitly against Relativization (BGS), Natural Proofs (RR), and Algebrization (AW).

```bash
python3 -B examples/worked_run.py    # < 0.1s concrete tour + failing twins
./verify_all.sh                      # full 5-stage verification gate
```

---

## 2. Theorem Ledger & Standing

| Label | Result | Standing | Machine Check |
| :--- | :--- | :--- | :--- |
| `thm:p_incidence` | Lossless split, origin coboundary & additive gauge annihilation | **unconditional** | Lean 4 (`mac_lane_2cocycle`, `gauge_shift_preserves_defect`, `origin_coboundary_involution`) + `P1` |
| `thm:p_law2_collapse` | Law-2 multiplicative-complexity affine-collapse bound $C_\wedge(f) \ge \operatorname{ac}(f)$ | **unconditional** | Lean 4 (`law2_affine_zero`, `law2_and_exact_polar`, `law2_and_hyperplane_collapse`) + `P2` |
| `thm:p_contraction` | Deterministic `AND`-gate witness-fold contraction $O(2^{\min(m, C_\wedge)})$ | **unconditional** | Lean 4 (`and_branch_leaf_bound`) + Z3 `P3` |
| `prop:p_telescope` | Shared-DAG semantic-potential telescoping bridge | **conditional** | Lean 4 (`gate_budget_telescope`) + `P4` |
| `thm:p_curvature_tiers` | 3-tier curvature dissolution ($\Delta^2, \Delta^3$), $t$-blind $2^{t+1}$ floor, non-functional CNF fiber, & $D_3$ vs. $A_5$ | **unconditional** | Lean 4 (`tier2_quadratic_diff3_zero`, `tier3_clause_diff3_nonzero`, `cnf_nonfunctional_syndrome_fiber`) + `P5` |
| `thm:p_ten_interrogative_eversion` | Complement-polarized Horn zero hallucination ($3^k$ vs $4^k+1$), $10$-polarity $3$-reader gate closure, faithful $10$-role SAT scene & dual minimal packing | **unconditional** | Lean 4 (`polarized_horn_zero_hallucination`, `ten_two_input_gates_zero_closing_pairs`) + `P6` |
| `thm:p_top_conjunction_contraction` | Polarized top-level conjunction pinning & affine-rank contraction $O(2^{\min(m-r_{\mathrm{aff}}, k_{\mathrm{int}})})$ | **unconditional** | Lean 4 (`top_conjunction_zero_branch_pinning`, `affine_rank_contraction_exponent_le`) + `P6` |
| `open:p_vs_np_endpoint` | Superpolynomial non-naturalized potential past $O(n)$ or poly contraction past $\min(m-r_{\mathrm{aff}}, k_{\mathrm{int}})$ | **open** | Explicitly isolated (`LTX-0` enforced) |

---

## 3. Navigation

- **Manuscript:** [`arxiv_submission/Boolean_Residual.tex`](arxiv_submission/Boolean_Residual.tex)
- **Reviewer Guide:** [`FOR_REVIEWERS.md`](FOR_REVIEWERS.md) · **Scene Audit:** [`SCENE.md`](SCENE.md) · **Open Frontier:** [`OPEN_STATEMENTS.md`](OPEN_STATEMENTS.md)
- **Pure-`Init` Lean 4 Kernel:** [`lean/BooleanKernel/IncidenceAndCollapse.lean`](lean/BooleanKernel/IncidenceAndCollapse.lean)
- **Verifier:** [`explore/verification/verify_boolean_collapse_and_contraction.py`](explore/verification/verify_boolean_collapse_and_contraction.py)

[Explore connected scenes](https://github.com/TheCosmicPattern/TheCosmicPattern/blob/main/ATLAS.md#where-does-the-argument-still-have-to-cross-scales) · [Workshop map](https://github.com/TheCosmicPattern/TheCosmicPattern).
