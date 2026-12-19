# Boolean Incidence Transport, Law-2 Affine Collapse & AND-Gate Contraction for P vs. NP

Reading a Boolean function by its first derivatives at the all-ones corner splits $B_r = \mathbb{F}_2[x_1,\dots,x_r]/(x_i^2 - x_i)$ losslessly into $(N_r(f), J_r(f))$ without losing circuit complexity, yet linear section defects can be gauged away completely in $O(r)$ gates (`Theorem 1`). Moving to the **Law-2 flat additivity defect** $\mathcal{K}_f(u,v) = f(u+v) \oplus f(u) \oplus f(v) \oplus f(0)$ (`Relational Distinction`, Theorem 2) isolates `AND`-gate nonlinearity cleanly from free `XOR`/`NOT` gates, yielding both an exact multiplicative-complexity lower bound and an exact deterministic sub-$2^m$ Circuit-SAT contraction.

> **Verify everything locally in one command:** `./verify_all.sh` (manifest + exact $\mathbb{F}_2$ & Z3 SMT verifiers with failing twins + pure-`Init` Lean 4 kernel + `tectonic` `0pt` overfull build + `LTX-0` claim-typing gate + SVG Theorem DAG).

---

**Workshop connection.** The [unrestricted source-arity theorem](https://github.com/TheCosmicPattern/axioms/blob/main/axioms/residual_closure.md#source-arity-and-retained-return) distinguishes one output bit, direct native forbidden-partial arity, and reconstruction with auxiliary gates. Binary implementation is not evidence that the source relation is pairwise; nor does native arity alone establish a circuit lower bound. [Shared atlas](https://github.com/TheCosmicPattern/TheCosmicPattern/blob/main/ATLAS.md#when-the-missing-relation-becomes-the-next-calculation).

## 1. The Four Pillars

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
