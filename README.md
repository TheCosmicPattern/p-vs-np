# P versus NP — Boolean Circuits, Multiplicative Complexity & Witness Contraction

> **Navigation:** [`TheCosmicPattern`](https://github.com/TheCosmicPattern/TheCosmicPattern) › [Scene Atlas: Crossing scales](https://github.com/TheCosmicPattern/TheCosmicPattern/blob/main/ATLAS.md#where-does-the-argument-still-have-to-cross-scales) › **`p-vs-np`** · [`SCENE.md`](SCENE.md) · [Worked Example](examples/worked_run.py) · [Open Statements](OPEN_STATEMENTS.md) · Peers: [`relational-distinction`](https://github.com/TheCosmicPattern/relational-distinction) · [`dossiers`](https://github.com/TheCosmicPattern/dossiers) · [`Rubicon`](https://github.com/TheCosmicPattern/Rubicon) · [`axioms`](https://github.com/TheCosmicPattern/axioms)

**Can the same assignment work twice?** A check that asks for a zero and another that asks for a one can both succeed on the same bit if they get separate witnesses. Requiring a common witness changes the answer. [Run the example](examples/worked_run.py) and [try the failing comparison](FOR_REVIEWERS.md).

## Outstanding Findings

The paper studies how to keep that association when a calculation changes form. P versus NP remains [open](OPEN_STATEMENTS.md).

| Question | Test a consequence | Where to look |
|---|---|---|
| Does the circuit give us the cheapest representation? | In P3 there are 20 witness bits and six AND gates. The bound gives 64 branches. The run checks its answer with Z3. Count the gates in the supplied circuit separately from the minimum over all circuits. | [Theorem 3](arxiv_submission/Boolean_Residual.tex) and [the two gate counts](NOTATION.md) |
| What changes when several outputs share gates? | For one quadratic output, half the alternating polar rank gives its exact AND cost. Try the same question with all the outputs present. | [Quadratic case](SCENE.md#close-the-entire-quadratic-scene-exact-and-complexity-from-polar-rank) and [joint outputs](SCENE.md#when-many-outputs-share-the-same-gates) |
| What did a yes answer leave unresolved? | Count accepted assignments. Then change which positions can be refreshed together, keeping the one-position frequencies fixed. | [Simultaneous witnesses](SCENE.md#retain-the-simultaneous-accepted-witnesses-in-an-affine-contraction) and [the changed law](SCENE.md#which-witnesses-read-the-law) |

<a id="1-the-four-pillars"></a>
## 1. Formal Core (`Theorems 1–3, Proposition 4`)

The first differences at the all-ones corner need a residual to recover the function. Changing the section can remove an addition defect. On an affine subspace the [defect has to be translated](NOTATION.md). In Theorem 3 a common assignment must survive every test on its branch. Proposition 4 states a conditional route to separation. Its potential and growth estimates remain to be supplied.

## Two sets of ten classes and one reversible bit

The [P6 program](explore/verification/verify_ten_interrogative_eversion.py) considers the 64 unordered triples of two-input gates that each depend on both inputs and together distinguish all four inputs. Permit swapping the inputs, flipping both together and reversing all outputs. Those operations commute. Now keep the outputs fixed and allow swapping inputs and flipping either input. Both rules give ten classes with the same sizes.

Number a gate by the mask whose bit $i$ gives its output at input $i$ in binary order. The triples `(1,2,4)` and `(7,11,13)` share only the first label. The starting triple and `(1,2,8)` share only the second. **What would you have to remember to recover either label given the other?**

The 18 occupied cells consist of two isolated pairs of labels and four two-by-two rectangles. Within each rectangle one bit records whether the row and column indices agree. Either label identifies the rectangle, so this bit recovers the other label. Even both labels together leave two, four or eight possible triples. Compare [auxiliary observations in Relational Distinction](https://github.com/TheCosmicPattern/relational-distinction/blob/main/RH_UNIFIED_MANUSCRIPT.md#what-information-can-an-auxiliary-observation-use).

## 2. Theorem Ledger & Standing

The [paper and interactive claim list](https://thecosmicpattern.github.io/p-vs-np/) give each statement, its standing, prerequisites and later uses. Offline, see the [claim map](docs/governance/THEOREM_DAG.json), [paper source](arxiv_submission/Boolean_Residual.tex) and [review guide](FOR_REVIEWERS.md). Read the [Lean declarations](lean/BooleanKernel/IncidenceAndCollapse.lean) for the precise algebraic steps formalized. The finite orbit calculation runs in Python.

```bash
python3 -B examples/worked_run.py
python3 -B tools/check_tex_parity.py --run
./verify_all.sh
```

The first command works with the Python standard library. The second checks the manuscript companions and runs them separately with `z3-solver` installed. The last also builds the Lean library, PDF and diagram. [See the requirements](SECURITY.md).

## 3. Navigation & Peer Repositories

- [P1–P5](explore/verification/verify_boolean_collapse_and_contraction.py) and [P6](explore/verification/verify_ten_interrogative_eversion.py) check different claims. The [correction record](ERRATA.md) identifies the changed hypotheses.
- The [Lean configuration](lean/lakefile.toml) pins the shared [proof library](https://github.com/TheCosmicPattern/relational-distinction/blob/main/lean/CROSS_KERNEL_MAP.md). [Main.lean](lean/Main.lean) names the imported comparisons, including the binary and radix examples.
- Follow the [workshop atlas](https://github.com/TheCosmicPattern/TheCosmicPattern/blob/main/ATLAS.md#where-does-the-argument-still-have-to-cross-scales) to compare Horn closure in [Dossiers](https://github.com/TheCosmicPattern/dossiers), weighted counts in [Rubicon](https://github.com/TheCosmicPattern/Rubicon) and the cost of retaining a distinction in [Axioms](https://github.com/TheCosmicPattern/axioms).
