# Can the same witness satisfy both clauses?

One clause requires a bit to be zero and another requires it to be one. Each has a witness. If we forget which bit value made the first clause true, both checks can pass even though the conjunction is impossible.

In [P4 · shared witnesses](arxiv_submission/anc/verify_boolean_collapse_and_contraction.py) compare keeping the same assignment throughout with forgetting it early. Then use [P6 · polarity and gate counts](arxiv_submission/anc/verify_ten_interrogative_eversion.py) to check which distinctions survive changes of representation.

Run `python3 -B tools/check_tex_parity.py --run` with Python and `z3-solver`. It checks both manuscript companions against the [manifest](docs/governance/MANIFEST.txt) and runs them separately. Use `./verify_all.sh` for the example, Lean proofs, paper and diagram as well.

## Check the finite claims

1. **Lean 4 algebraic proofs** (warnings treated as errors)
   - Inspect [`lean/BooleanKernel/IncidenceAndCollapse.lean`](lean/BooleanKernel/IncidenceAndCollapse.lean): verifies `mac_lane_2cocycle`, `gauge_shift_preserves_defect`, `additive_section_zero_defect`, `xor_split_reconstruct`, `origin_coboundary_involution`, `two_bit_guard_recovers`, `law2_affine_zero`, `law2_and_exact_polar`, `law2_and_hyperplane_collapse`, `gate_budget_telescope`, and `and_branch_leaf_bound`.
2. **P1 through P5, including the independent Z3 comparison**
   - `P1`: exhaustive 256/256 3-variable split + origin coboundary + defect span ranks through $r=5$ + additive gauge zero-defect witness.
   - `P2`: Law-2 polar rank of `BENT_6` (`6 -> ac=3`) vs. `PARITY_6` failing twin (`0`) and `OR_6` (`J_6 = 0`).
   - `P3`: dense 20-bit circuit (`2^20 = 1,048,576` leaves) with `k=6` `AND` gates solved in `<= 64` leaves (`Z3=sat`), and `k=2` UNSAT certified in `4` leaves (`Z3=unsat`).
   - `P4`: early-forget shared-witness failing twin + `U59` SAT/UNSAT collision guard on `J_2 = (0,0)`.

## Which claims remain open?

The [two branches](OPEN_STATEMENTS.md) both require uniform arguments. A check on one supplied circuit establishes neither branch.

* **Theorem 2.** Codimension in $\mathbb F_2^n$ cannot exceed $n$. The stated affine-collapse invariant reaches $n/2$ on the bent quadratic examples and zero on parity. It cannot establish a superlinear lower bound by itself.
* **Theorems 3 and 7.** Count the gates in the supplied representation. A smaller equivalent representation would need to be supplied or constructed. Require the same witness to satisfy every dependent row and every output. The 18-conjunct positive trial and 16-conjunct negative control have different inputs.
* **Theorem 6.** Compare the two actions on the same 64 triples. The Lean XOR lemma checks the bit inversion. The finite orbit comparison is in Python. At width zero even an empty relation needs separate treatment if empty conjunctions are included.
* **Classical barriers.** Access to the circuit diagram changes what one can inspect. It does not establish that an argument bypasses relativization, natural proofs or algebrization. Check the uniformity and cost conditions in the [paper](arxiv_submission/Boolean_Residual.tex) before applying a circuit lower-bound comparison.

## Errata

See [the corrections to 9753776](ERRATA.md) for the translated defect, supplied gate counts, the width-zero exception and the two group actions.

## Questions and verification reports

The [issue list](https://github.com/TheCosmicPattern/p-vs-np/issues) includes questions opened by the project. For a reproducibility report, include the commit, command, input and expected result. For example, if the submission check passes despite a missing companion, name the source file and the copy the check should have required. [Report a verification discrepancy or a mathematical objection.](https://github.com/TheCosmicPattern/p-vs-np/issues/new/choose)
