# P versus NP — Boolean Circuits, Multiplicative Complexity & Witness Contraction

> **Navigation:** [`TheCosmicPattern`](https://github.com/TheCosmicPattern/TheCosmicPattern) › [Scene Atlas: Crossing scales](https://github.com/TheCosmicPattern/TheCosmicPattern/blob/main/ATLAS.md#where-does-the-argument-still-have-to-cross-scales) › **`p-vs-np`** · [`SCENE.md`](SCENE.md) · [Worked Example](examples/worked_run.py) · [Open Statements](OPEN_STATEMENTS.md) · Peers: [`relational-distinction`](https://github.com/TheCosmicPattern/relational-distinction) · [`dossiers`](https://github.com/TheCosmicPattern/dossiers) · [`Rubicon`](https://github.com/TheCosmicPattern/Rubicon) · [`axioms`](https://github.com/TheCosmicPattern/axioms)

**A circuit with 20 witness variables and six `AND` gates needs at most `64` affine branches, not `1,048,576` individual assignments.** Free `XOR` and `NOT` gates preserve affine structure while nonlinear `AND` gates govern the branching budget — separating the size of a represented Boolean scene from the number of nonlinear relations needed to decide it. Each branch imposes joint conditions on the witness space; the decision can become determined while individual witnesses remain indistinguishable. Pairs a pure-`Init` Lean 4 kernel, Z3 SMT cross-checks, and an `amsart` manuscript while keeping uniform polynomial/superpolynomial bounds explicitly isolated in [`OPEN_STATEMENTS.md`](OPEN_STATEMENTS.md).

---

## Outstanding Findings

Every theorem below is verified by Lean 4 and/or Z3 SMT (`./verify_all.sh`); uniform complexity bounds (`P` vs. `NP`) remain explicitly open:

| Finding | Bottom-Line Verified Result | Verification | Source |
|---|---|---|---|
| **Exponential Witness Contraction (`Thm 3`)** | Deterministic $\mathbb{F}_2$ Gaussian witness-fold decides circuit-SAT in $O(2^{\min(m, C_\wedge(V))}\mathrm{poly}(\lvert V\rvert))$ — collapsing a dense 20-variable circuit (**`1,048,576` assignments**) with `6` `AND` gates and unlimited `XOR`/`NOT` into **`≤ 64` affine branches** (sharpened by top-conjunction pinning to $O(2^{\min(m-r_{\mathrm{aff}}, k_{\mathrm{int}})})$). | Lean 4 (`and_branch_leaf_bound`, `affine_rank_contraction_exponent_le`) + Z3 `P3, P6` | [`examples/worked_run.py`](examples/worked_run.py) · [`arxiv_submission/Boolean_Residual.tex`](arxiv_submission/Boolean_Residual.tex) |
| **Exact Quadratic `AND` Complexity (`Thm 2`)** | For **every** quadratic Boolean function — even allowing arbitrary higher-degree intermediate gates — **half the alternating polar rank equals the exact `AND` complexity**, and every $k$-`AND` DAG partitions $\mathbb{F}_2^n$ into $\le 2^k$ affine cells with $\mathcal{K}_f \equiv 0$. | Lean 4 (`law2_and_exact_polar`, `law2_and_hyperplane_collapse`) + `P2` | [`SCENE.md`](SCENE.md#close-the-entire-quadratic-scene-exact-and-complexity-from-polar-rank) |
| **Zero-Hallucination Polarized Horn & `3`-of-`4` Non-Affinity (`Thm 6`)** | Complement-polarized Horn lifting eliminates false intersections (`3^k` vs. `4^k + 1`), proves every `3`-of-`4` Boolean incidence is non-affine (`three_of_four_incidence_non_affine`, `orbit_color_return`, `translated_and_leaf`), equips accepted affine cells with exact joint counts & independent-prior probabilities from their actual constraint ranks, and proves 3-tier curvature dissolution ($\Delta^2, \Delta^3$, $t$-blind $2^{t+1}$ floor, $D_3$ vs. $A_5$). | Lean 4 (`polarized_horn_zero_hallucination`, `three_of_four_incidence_non_affine`, `tier3_clause_diff3_nonzero`) + `P5, P6` | [`SCENE.md`](SCENE.md#retain-the-simultaneous-accepted-witnesses-in-an-affine-contraction) · [`lean/BooleanKernel/IncidenceAndCollapse.lean`](lean/BooleanKernel/IncidenceAndCollapse.lean) |
| **Explicit 3-Barrier Audit (`Prop 4`)** | Shared-DAG semantic-potential telescoping $\lvert C_n\rvert \ge L(n)/B(n) - O(r)$ is explicitly audited against Relativization (BGS), Natural Proofs (RR), and Algebrization (AW) with the open separation barrier pinned. | Lean 4 (`gate_budget_telescope`) + `P4` | [`OPEN_STATEMENTS.md`](OPEN_STATEMENTS.md) · [`FOR_REVIEWERS.md`](FOR_REVIEWERS.md) |

```bash
python3 -B examples/worked_run.py    # < 0.1s concrete tour + failing twins
./verify_all.sh                      # Lean 4, Z3, exact binary arithmetic, manifest, PDF & theorem ledger
```

[Work a small example](examples/worked_run.py) · [Paper](arxiv_submission/Boolean_Residual.tex) · [Review, corrections and reports](FOR_REVIEWERS.md) · [Open statements](OPEN_STATEMENTS.md)

---

<a id="1-the-four-pillars"></a>

## 1. Formal Core (`Theorems 1–3, Proposition 4`)

1. **Lossless incidence split, origin coboundary & additive gauge (`Theorem 1`):** $\Phi_\epsilon(f) = (N_\epsilon(f), J_r(f))$ is a complexity-preserving bijection (`C(N_0(f)) <= c C(f) + O(r)`), empty-product origin $e_1(0) = 1$ shifts $e_0(0) = 0$ by the exact coboundary $\mathbf{1}_{\{s=0\}}$, and the additive section $\ell(s) = \sum_{i\in s} x_i$ annihilates all linear defects in $O(r)$ gates.
2. **Multiplicative-complexity affine-collapse bound (`Theorem 2`):** Any shared circuit DAG with $k$ `AND` gates (unlimited `XOR`/`NOT` gates and fanout) partitions $\mathbb{F}_2^n$ into $\le 2^k$ affine subspaces of codimension $\le k$ on which $\mathcal{K}_f \equiv 0$, yielding $C_\wedge(f) \ge \max(\mathrm{ac}(f), \lceil\log_2 \chi_{\mathrm{aff}}(f)\rceil)$ — exact on `PARITY_n` ($= 0$) and bent symplectic quadratic forms ($= n/2$).
3. **Deterministic `AND`-gate witness-fold contraction (`Theorem 3`):** Decides $\mathrm{SAT}(x) = 1 + \prod_{w\in\mathbb{F}_2^m}(1 + V(x,w))$ (returning an explicit witness or certifying UNSAT) via $\mathbb{F}_2$ Gaussian elimination over the reduced branch tree, cross-checked against Z3 SMT.
4. **Semantic-potential telescoping & three-barrier audit (`Proposition 4`):** Exact DAG telescoping $|C_n| \ge L(n)/B(n) - O(r)$ isolates where non-naturalized superpolynomial potentials must break past $O(n)$.

---

## 2. Theorem Ledger & Standing

| Label | Result | Standing | Machine Check |
| :--- | :--- | :--- | :--- |
| `thm:p_incidence` | Lossless split, origin coboundary & additive gauge annihilation | **unconditional** | Lean 4 (`mac_lane_2cocycle`, `gauge_shift_preserves_defect`, `origin_coboundary_involution`) + `P1` |
| `thm:p_law2_collapse` | Law-2 multiplicative-complexity affine-collapse bound $C_\wedge(f) \ge \mathrm{ac}(f)$ | **unconditional** | Lean 4 (`law2_affine_zero`, `law2_and_exact_polar`, `law2_and_hyperplane_collapse`) + `P2` |
| `thm:p_contraction` | Deterministic `AND`-gate witness-fold contraction $O(2^{\min(m, C_\wedge)})$ | **unconditional** | Lean 4 (`and_branch_leaf_bound`) + Z3 `P3` |
| `prop:p_telescope` | Shared-DAG semantic-potential telescoping bridge | **conditional** | Lean 4 (`gate_budget_telescope`) + `P4` |
| `thm:p_curvature_tiers` | 3-tier curvature dissolution ($\Delta^2, \Delta^3$), $t$-blind $2^{t+1}$ floor, non-functional CNF fiber, & $D_3$ vs. $A_5$ | **unconditional** | Lean 4 (`tier2_quadratic_diff3_zero`, `tier3_clause_diff3_nonzero`, `cnf_nonfunctional_syndrome_fiber`) + `P5` |
| `thm:p_ten_interrogative_eversion` | Complement-polarized Horn zero hallucination ($3^k$ vs $4^k+1$), `3`-of-`4` incidence non-affinity, $10$-polarity $3$-reader gate closure, faithful $10$-role SAT scene & dual minimal packing | **unconditional** | Lean 4 (`polarized_horn_zero_hallucination`, `three_of_four_incidence_non_affine`, `orbit_color_return`, `ten_two_input_gates_zero_closing_pairs`) + `P6` |
| `thm:p_top_conjunction_contraction` | Polarized top-level conjunction pinning & affine-rank contraction $O(2^{\min(m-r_{\mathrm{aff}}, k_{\mathrm{int}})})$ | **unconditional** | Lean 4 (`top_conjunction_zero_branch_pinning`, `affine_rank_contraction_exponent_le`) + `P6` |
| `open:p_vs_np_endpoint` | Superpolynomial non-naturalized potential past $O(n)$ or poly contraction past $\min(m-r_{\mathrm{aff}}, k_{\mathrm{int}})$ | **open** | Explicitly isolated (`LTX-0` enforced) |

---

## 3. Navigation & Peer Repositories

- **Manuscript & Review:** [`arxiv_submission/Boolean_Residual.tex`](arxiv_submission/Boolean_Residual.tex) · [`FOR_REVIEWERS.md`](FOR_REVIEWERS.md) · [`SCENE.md`](SCENE.md) · [`OPEN_STATEMENTS.md`](OPEN_STATEMENTS.md)
- **Lean 4 & Verifier:** [`lean/BooleanKernel/IncidenceAndCollapse.lean`](lean/BooleanKernel/IncidenceAndCollapse.lean) · [`verify_boolean_collapse_and_contraction.py`](explore/verification/verify_boolean_collapse_and_contraction.py)
- **Peers across [`TheCosmicPattern`](https://github.com/TheCosmicPattern):** Shares Law 2, auxiliary recovery (`1` vs. `3` bits), and the `190`-theorem bare-`Init` Lean 4 core (pinned via [`lean/lakefile.toml`](lean/lakefile.toml) and verified in [`lean/Main.lean`](lean/Main.lean), including `binary_midy_pointwise_affine_barrier` and `binary_power_radices_trapped_on_plane_A_vs_decimal_exchange` — Base De-Centering: over $\mathbb{F}_2$, every pointwise map is affine and every power-of-two radix $2^k \bmod 7 \in \{1,2,4\}$ stays trapped on Fano Plane $A$, while nonlinear `AND` gates carry the entire branching defect — mapped in [`CROSS_KERNEL_MAP.md`](https://github.com/TheCosmicPattern/relational-distinction/blob/main/lean/CROSS_KERNEL_MAP.md)) with [`relational-distinction`](https://github.com/TheCosmicPattern/relational-distinction), complement-polarized Horn closure with [`dossiers`](https://github.com/TheCosmicPattern/dossiers) (`BM-06`), weighted witness counts with [`Rubicon`](https://github.com/TheCosmicPattern/Rubicon), and arbitrary-arity 1-bit retention with [`axioms`](https://github.com/TheCosmicPattern/axioms).

[Explore connected scenes](https://github.com/TheCosmicPattern/TheCosmicPattern/blob/main/ATLAS.md#where-does-the-argument-still-have-to-cross-scales) · [Workshop Root (`TheCosmicPattern`)](https://github.com/TheCosmicPattern/TheCosmicPattern)
