# Scene-as-Carrier Audit — P versus NP

- **Native Scene:** The Boolean quotient ring $B_r = \mathbb{F}_2[x_1,\dots,x_r]/(x_i^2 - x_i)$, shared Boolean circuit DAGs over $\{\mathrm{XOR}, \mathrm{AND}, 1\}$, the Law-2 flat additivity defect $\mathcal{K}_f(u,v) = f(u+v)+f(u)+f(v)+f(0)$, and the exact quantified Cook witness fold $\mathrm{SAT}_n(x) = 1 + \prod_w (1 + V_n(x,w))$.
- **Retired Carriers:** Fixed rank-3 `[7,4,3]` Hamming charts treated as asymptotic hardness proxies, linear section 2-cocycles $\kappa_0(s,t)$ treated as section-independent lower bounds (refuted by `Theorem 1(c)` additive gauge $\ell$), and uncoupled early-forget existential elimination.

| Admissible Scene | Reading / Operator | Target | Preserved Offset / Law | Explicit Failing Twin |
| :--- | :--- | :--- | :--- | :--- |
| Boolean ring $B_r$ | First differences $J_r(f)$ + section $e_0$ | Lossless residual $N_0(f)$ | Bijection, $C(N_0) \le c\,C(f) + O(r)$, origin coboundary $\mathbf{1}_{\{s=0\}}$ (`Thm 1`) | Additive gauge $\ell$ kills linear defects; `U59` $J_2=(0,0)$ collision (`P1, P4`) |
| Shared DAGs with $k$ `AND` gates | Law-2 defect $\mathcal{K}_f(u,v)$ | Multiplicative complexity $C_\wedge(f)$ | $2^k$-piece affine partition, $C_\wedge \ge \operatorname{ac}(f)$ (`Thm 2`) | `PARITY_6` ($\mathcal{K} \equiv 0$, $C_\wedge = 0$), `OR_6` ($J_6 = 0$) (`P2`) |
| Cook witness fold `(T.10)` | Topological `AND`-gate branching | Deterministic SAT / UNSAT | Exact $O(2^{\min(m, C_\wedge)}\operatorname{poly})$ contraction (`Thm 3`) | Early-forget shared-witness elimination (`P3, P4`) |
| Boolean curvature & group programs | $\Delta^2, \Delta^3$, $t$-marginals, $[G,G]$ | Curvature dissolution & non-solvability | $\Delta^2=0$ (XOR) $\to \Delta^3=0$ (Dickson $\le n/2$) $\to \Delta^3=1$ (3-SAT); $\|\delta\|_1 \ge 2^{t+1}$; $[A_5,A_5]=A_5$ | Non-functional CNF fiber `000`/`100` (`dist 1` vs `2`); solvable $D_3$ collapses (`P5`) |
| 10-interrogative omitted-relation SAT scene & top-conjunction pinning | Polarized lift $\iota(x)=(x,\bar{x})$, $D_4$ gate orbits, faithful 10-role SAT maps, Reiter dual packing, top-conjunction pinning | Zero-hallucination closure & $O(2^{\min(m-r_{\mathrm{aff}}, k_{\mathrm{int}})})$ contraction | $0$ polarized hallucinations vs $4^k+1$ unpolarized; $0$ pairs / $64$ triples / $10$ $D_4$ orbits; dual `(x0..x3)`/`(C0..C3)` size-$4$ packings; $\operatorname{dist}^2=3$; $24$-bit $18$-clause verifier solved in $\le 16$ leaves vs $2^{21}$ naive (`Thm 6–7`) | Unpolarized Horn hallucinates $(4/3)^k$ exponential phantoms; UNSAT twin refuted cleanly (`P6`) |
| Subcircuit DAG complex $K_n$ | Rewrite-invariant potential $I_n$ | Uniform circuit lower bound | $|C_n| \ge L(n)/B(n) - O(r)$ (`Prop. 4`) | Tracked `open` in `THEOREM_DAG.json` (`LTX-0`, BGS/RR/AW audit) |

## Close the entire quadratic scene: exact AND complexity from polar rank

For a quadratic Boolean function f:F₂^n→F₂ (algebraic normal form of degree at most two), the Law-2 defect K_f(u,v)=f(u+v)+f(u)+f(v)+f(0) is an alternating bilinear form. Let its rank be 2s. Then the exact multiplicative complexity with free XOR, constants and fanout and two-input AND is

    C_AND(f) = s.

For the lower bound, follow any nonempty branch of the native AND-gate contraction. Before each AND, both its inputs are affine on the current cell; pin one of them to a constant, reducing the dimension of that nonempty affine cell by at most one. The product is now affine and the invariant continues through the DAG. A circuit with k AND gates therefore has a nonempty affine cell x₀+U of dimension at least n−k on which f is affine. Its second differences restrict to K_f|_(U×U)=0; U is isotropic. The radical has dimension n−2s, and in the nondegenerate alternating quotient of dimension 2s an isotropic subspace has dimension at most s (by inclusion in its orthogonal complement). Thus dim U≤n−s, so k≥s. This remains valid for circuits using higher-degree intermediate gates.

For the matching construction, split the alternating form into s hyperbolic pairs and its radical: choose a pair with K(a,b)=1 and split its two-dimensional nondegenerate span off orthogonally, then iterate. In the resulting dual coordinates ℓ_i,m_i, the quadratic function Σ_i ℓ_i(x)m_i(x) has exactly polar form K_f. Their difference has identically zero Law-2 defect, hence is affine (subtract its value at zero and use the defining additive identity). XOR implements that affine difference for free. Exactly s AND gates suffice.

This is the classical quadratic multiplicative-complexity mechanism returned through the corpus's native Law-2 and branch relation. It computes an exact complexity for every quadratic input, not just a lower bound or a particular syntactic circuit. Cubic clauses have nonconstant second differences; the same polar-rank calculation must not be applied to arbitrary Boolean functions. The Lean file [IncidenceAndCollapse](lean/BooleanKernel/IncidenceAndCollapse.lean) currently formalizes the one-gate polar identity, hyperplane collapse and binary branch count, not this entire symplectic proof. [Exact small-case replay](https://github.com/TheCosmicPattern/TheCosmicPattern/blob/main/tools/check_relational_returns.py).

## Retain the simultaneous accepted witnesses in an affine contraction

The gate contraction yields disjoint affine cells $x_i+U_i$ with an affine output on each. Intersect each cell with the output requirement $f(x)=1$ and any actual additional affine readings; discard empty intersections and retain the resulting accepted cells $a_i+V_i$. Their exact number of witnesses is $\sum_i2^{\dim V_i}$, not the size of the largest cell or the number of branches. Further simultaneous linear readings $Lx=b$ leave

$$\sum_{i:\ b-La_i\in L(V_i)} 2^{\dim V_i-\dim L(V_i)}$$

witnesses. This follows by solving the entire restricted linear system per cell: translations in its kernel give every solution exactly once, and disjointness is preserved. In particular each reading may be attainable among accepted witnesses even when their joint vector is not. If a scene observes only existence of a witness, the positive sums produce the same affirmative answer; a change in the count or in the affine cells can nevertheless change a subsequent joint inference. This is the native Boolean version of retaining actual trace fibres; it does not supply a polynomial-time bound on the number of cells or solve P versus NP.
