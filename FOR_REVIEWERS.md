# Review: results, questions and evidence

## Ward 1 — Unconditional Results
1. **Pure-`Init` Lean 4 Kernel (`12` build jobs, `< 3s`, zero Mathlib, zero `sorry`, `warningAsError = true`):**
   - Inspect [`lean/BooleanKernel/IncidenceAndCollapse.lean`](lean/BooleanKernel/IncidenceAndCollapse.lean): verifies `mac_lane_2cocycle`, `gauge_shift_preserves_defect`, `additive_section_zero_defect`, `xor_split_reconstruct`, `origin_coboundary_involution`, `two_bit_guard_recovers`, `law2_affine_zero`, `law2_and_exact_polar`, `law2_and_hyperplane_collapse`, `gate_budget_telescope`, and `and_branch_leaf_bound`.
2. **Exact $\mathbb{F}_2$ + Z3 SMT Verifier (`explore/verification/verify_boolean_collapse_and_contraction.py`):**
   - `P1`: exhaustive 256/256 3-variable split + origin coboundary + defect span ranks through $r=5$ + additive gauge zero-defect witness.
   - `P2`: Law-2 polar rank of `BENT_6` (`6 -> ac=3`) vs. `PARITY_6` failing twin (`0`) and `OR_6` (`J_6 = 0`).
   - `P3`: dense 20-bit circuit (`2^20 = 1,048,576` leaves) with `k=6` `AND` gates solved in `<= 64` leaves (`Z3=sat`), and `k=2` UNSAT certified in `4` leaves (`Z3=unsat`).
   - `P4`: early-forget shared-witness failing twin + `U59` SAT/UNSAT collision guard on `J_2 = (0,0)`.

## Ward 2 — Three Hard Referee Questions
1. **Does this claim to solve $\mathcal{P}$ vs. $\mathcal{NP}$?**
   **No.** `open:p_vs_np_endpoint` is explicitly typed `open` and enforced by `LTX-0`.
2. **Why does `Theorem 2` (`Law-2 affine collapse`) not immediately prove superlinear lower bounds?**
   Subspace codimension on $\mathbb{F}_2^n$ is bounded above by $n$, so $\mathrm{ac}(f) \le n$ caps at linear lower bounds ($n/2$ on bent quadratic forms). The theorem explains *why* every subspace-collapse invariant stalls at $O(n)$ while cleanly separating nonlinear `AND` gates from `PARITY` (`0`).
3. **How do the three classical barriers (BGS, RR, AW) apply?**
   Audited explicitly in Section 3 of `Boolean_Residual.tex`: white-box `AND`-gate contraction (`Theorem 3`) operates directly on circuit DAG structure rather than black-box truth tables or oracles, matching the exact regime of Williams's circuit-SAT lower-bound duality if pushed past $C_\wedge(V) \ge m$.

## Errata

See [`ERRATA.md`](ERRATA.md) for the corrections logged after `9753776` (elementary abelian polarity group, `P6` square action, Theorem 2 translated defect, Theorems 3 and 7 gate counts, and Theorem 6(a) width-zero empty-relation exception).

## Questions and verification reports

The [issue list](https://github.com/TheCosmicPattern/p-vs-np/issues) includes questions opened by the project. For a reproducibility report, include the commit, command, input and expected result. For example, if the submission check passes despite a missing companion, name the source file and the copy the check should have required. [Report a verification discrepancy or a mathematical objection.](https://github.com/TheCosmicPattern/p-vs-np/issues/new/choose)
