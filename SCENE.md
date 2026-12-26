# Boolean Circuits, Polar Rank & Simultaneous Witness Fibers

> **Navigation:** [`TheCosmicPattern`](https://github.com/TheCosmicPattern/TheCosmicPattern) › [`p-vs-np`](README.md) › **`SCENE.md`** · [Worked Example](examples/worked_run.py) · [Reviewer Guide](FOR_REVIEWERS.md) · [Open Statements](OPEN_STATEMENTS.md)

- **Native Scene:** The Boolean quotient ring $B_r = \mathbb{F}_2[x_1,\dots,x_r]/(x_i^2 - x_i)$, shared Boolean circuit DAGs over $\{\mathrm{XOR}, \mathrm{AND}, 1\}$, the Law-2 flat additivity defect $\mathcal{K}_f(u,v) = f(u+v)+f(u)+f(v)+f(0)$, and the exact quantified Cook witness fold $\mathrm{SAT}_n(x) = 1 + \prod_w (1 + V_n(x,w))$.
- **Retired Carriers:** Fixed rank-3 `[7,4,3]` Hamming charts treated as asymptotic hardness proxies, linear section 2-cocycles $\kappa_0(s,t)$ treated as section-independent lower bounds (refuted by `Theorem 1(c)` additive gauge $\ell$), and uncoupled early-forget existential elimination.

| Admissible Scene | Reading / Operator | Target | Preserved Offset / Law | Explicit Failing Twin |
| :--- | :--- | :--- | :--- | :--- |
| Boolean ring $B_r$ | First differences $J_r(f)$ + section $e_0$ | Lossless residual $N_0(f)$ | Bijection, $C(N_0) \le c\,C(f) + O(r)$, origin coboundary $\mathbf{1}_{\{s=0\}}$ (`Thm 1`) | Additive gauge $\ell$ kills linear defects; `U59` $J_2=(0,0)$ collision (`P1, P4`) |
| Shared DAGs with $k$ `AND` gates | Law-2 defect $\mathcal{K}_f(u,v)$ | Multiplicative complexity $C_\wedge(f)$ | $2^k$-piece affine partition, $C_\wedge \ge \mathrm{ac}(f)$ (`Thm 2`) | `PARITY_6` ($\mathcal{K} \equiv 0$, $C_\wedge = 0$), `OR_6` ($J_6 = 0$) (`P2`) |
| Cook witness fold `(T.10)` | Topological `AND`-gate branching | Deterministic SAT / UNSAT | Exact $O(2^{\min(m, C_\wedge)}\mathrm{poly})$ contraction (`Thm 3`) | Early-forget shared-witness elimination (`P3, P4`) |
| Boolean curvature & group programs | $\Delta^2, \Delta^3$, $t$-marginals, $[G,G]$ | Curvature dissolution & non-solvability | $\Delta^2=0$ (XOR) $\to \Delta^3=0$ (Dickson $\le n/2$) $\to \Delta^3=1$ (3-SAT); $\|\delta\|_1 \ge 2^{t+1}$; $[A_5,A_5]=A_5$ | Non-functional CNF fiber `000`/`100` (`dist 1` vs `2`); solvable $D_3$ collapses (`P5`) |
| 10-role omitted-relation SAT scene & top-conjunction pinning | Polarized lift $\iota(x)=(x,\bar{x})$, $D_4$ gate orbits, faithful 10-role SAT maps, size-4 dual minimal packing, top-conjunction pinning | Zero-hallucination closure & $O(2^{\min(m-r_{\mathrm{aff}}, k_{\mathrm{int}})})$ contraction | $0$ polarized hallucinations vs $4^k+1$ unpolarized; $0$ pairs / $64$ triples / $10$ $D_4$ orbits; dual `(x0..x3)`/`(C0..C3)` size-$4$ packings; $\mathrm{dist}^2=3$; $24$-bit $18$-clause verifier solved in $\le 16$ leaves vs $2^{21}$ naive (`Thm 6–7`) | Unpolarized Horn hallucinates $(4/3)^k$ exponential phantoms; UNSAT twin refuted cleanly (`P6`) |
| Subcircuit DAG complex $K_n$ | Rewrite-invariant potential $I_n$ | Uniform circuit lower bound | $\lvert C_n\rvert \ge L(n)/B(n) - O(r)$ (`Prop. 4`) | Tracked `open` in `THEOREM_DAG.json` (`LTX-0`, BGS/RR/AW audit) |

## Close the entire quadratic scene: exact AND complexity from polar rank

For a quadratic Boolean function $f : \mathbb{F}_2^n \to \mathbb{F}_2$ (algebraic normal form of degree at most two), the Law-2 defect $\mathcal{K}_f(u,v) = f(u+v)+f(u)+f(v)+f(0)$ is an alternating bilinear form. Let its rank be $2s$. Then the exact multiplicative complexity with free XOR, constants, fanout, and two-input AND is

$$C_\wedge(f) = s.$$

For the lower bound, follow any nonempty branch of the native AND-gate contraction. Before each AND, both its inputs are affine on the current cell; pin one of them to a constant, reducing the dimension of that nonempty affine cell by at most one. The product is now affine and the invariant continues through the DAG. A circuit with $k$ AND gates therefore has a nonempty affine cell $x_0 + U$ of dimension at least $n - k$ on which $f$ is affine. Its second differences restrict to $\mathcal{K}_f|_{U \times U} = 0$; $U$ is isotropic. The radical has dimension $n - 2s$, and in the nondegenerate alternating quotient of dimension $2s$ an isotropic subspace has dimension at most $s$ (by inclusion in its orthogonal complement). Thus $\dim U \le n - s$, so $k \ge s$. This remains valid for circuits using higher-degree intermediate gates.

For the matching construction, split the alternating form into $s$ hyperbolic pairs and its radical: choose a pair with $\mathcal{K}_f(a,b) = 1$ and split its two-dimensional nondegenerate span off orthogonally, then iterate. In the resulting dual coordinates $\ell_i, m_i$, the quadratic function $\sum_{i=1}^s \ell_i(x) m_i(x)$ has exactly polar form $\mathcal{K}_f$. Their difference has identically zero Law-2 defect, hence is affine (subtract its value at zero and use the defining additive identity). XOR implements that affine difference for free. Exactly $s$ AND gates suffice.

This is the classical quadratic multiplicative-complexity mechanism returned through the corpus's native Law-2 and branch relation. It computes an exact complexity for every quadratic input, not just a lower bound or a particular syntactic circuit. Cubic clauses have nonconstant second differences; the same polar-rank calculation must not be applied to arbitrary Boolean functions. The Lean file [IncidenceAndCollapse](lean/BooleanKernel/IncidenceAndCollapse.lean) currently formalizes the one-gate polar identity, hyperplane collapse and binary branch count, not this entire symplectic proof. [Exact small-case replay](https://github.com/TheCosmicPattern/TheCosmicPattern/blob/main/tools/check_relational_returns.py).

### When many outputs share the same gates

Let $F=(f_1,\ldots,f_m)$ consist of arbitrary quadratic Boolean outputs on the same $n$ variables, with free XOR, constants and fanout. Denote by $W$ the linear span of their polar forms over $\mathbb F_2$ and by $d$ its dimension. The number of output names is incidental: affine combinations of outputs can be returned for free.

Every implementation with $k$ AND gates has $k\ge d$, even with higher-degree intermediate gates. Indeed every output is an affine combination of the original input bits and the $k$ actual gate outputs. In the vector space of all Boolean functions modulo affine functions, the output span has dimension $d$ (polarization is injective on quadratic classes), and is contained in the span of those $k$ gate classes. In addition, the attained gate-contraction argument produces one affine cell of dimension at least $n-k$ where **all** outputs are affine. Its direction space is simultaneously isotropic for every form in $W$. Thus the least codimension of a common isotropic subspace is also a lower bound, not a replacement for $d$.

For an upper construction, any collection of rank-two alternating forms whose linear span contains $W$ supplies one AND gate per form, by the scalar proof. In particular, if the rank-two elements of $W$ span $W$, choose a basis among them: **the exact joint complexity is $d$**. This conclusion holds against all circuits, not just circuits whose AND inputs are affine. It covers scenes where no single output list is a preferred basis; test the attained polar span. Outside this case the lower and upper bounds need not be identified without further work.

For the outputs $x_1x_2,\ldots,x_1x_n$ every nonzero linear combination has scalar complexity one, and setting $x_1=0$ makes every output affine on a common codimension-one cell. Nevertheless $d=n-1$, so all outputs together need exactly $n-1$ AND gates. The individual scalar bound and the best shared affine restriction both undercount the actual simultaneous task. If instead all the $f_i$ differ from the same quadratic $q$ only by affine terms, their repeated polar form costs only the scalar complexity of $q$, no matter how many outputs are requested. This relates the native Boolean notion of shared computation to the [simultaneous trace fibres](https://github.com/TheCosmicPattern/axioms/blob/main/axioms/residual_closure.md#when-differences-and-traces-retain-nonuniform-freedom), not a polynomial-time solution of arbitrary SAT.

## Retain the simultaneous accepted witnesses in an affine contraction

The gate contraction yields disjoint affine cells $x_i+U_i$ with an affine output on each. Intersect each cell with the output requirement $f(x)=1$ and any actual additional affine readings; discard empty intersections and retain the resulting accepted cells $a_i+V_i$. Their exact number of witnesses is $\sum_i2^{\dim V_i}$, not the size of the largest cell or the number of branches. Further simultaneous linear readings $Lx=b$ leave

$$\sum_{i:\ b-La_i\in L(V_i)} 2^{\dim V_i-\dim L(V_i)}$$

witnesses. This follows by solving the entire restricted linear system per cell: translations in its kernel give every solution exactly once, and disjointness is preserved. In particular each reading may be attainable among accepted witnesses even when their joint vector is not. If a scene observes only existence of a witness, the positive sums produce the same affirmative answer; a change in the count or in the affine cells can nevertheless change a subsequent joint inference. This is the native Boolean version of retaining actual trace fibres; it does not supply a polynomial-time bound on the number of cells or solve P versus NP.

The count has a weighted extension without enumerating witnesses inside a cell. If the actual prior has independent bits with probabilities $p_j$, a retained cell given by a consistent system $Ax=b$ of $r$ independent binary check rows has probability
$$2^{-r}\sum_{a\in\mathbb F_2^r}(-1)^{a\cdot b}\prod_{j:a\cdot A_j=1}(1-2p_j).$$
This is the expectation of $2^{-r}\sum_a(-1)^{a\cdot(Ax-b)}$, the indicator of the *whole* system. Sum this expression over the disjoint accepted affine cells; with $p_j=1/2$ it returns the uniform count divided by $2^n$. Exact evaluation for rational probabilities takes $O(2^r\mathrm{poly}(n))$ arithmetic operations per cell. But first pin all actual deterministic bits ($p_j=0$ or $1$) and discard inconsistent cells. On the remaining $N$ bits recompute the independent check rank $r$ and free dimension $d=N-r$. A cell mass can also be evaluated by summing the product probabilities of its $2^d$ witnesses using an affine basis. Selecting the less expensive of these two exact evaluations gives $O(2^{\min(d,r)}\mathrm{poly}(N))$ arithmetic operations per cell, including zero-dimensional cells and unconstrained cells. For rational priors a common denominator dividing the product of the input denominators suffices for the witness sum, so the exact bit lengths are bounded by a polynomial in the input size (and the Fourier sum admits the additional factor $2^r$ before division). The ranks and number of cells remain part of the scene. For a correlated prior the product must be replaced by its actual character expectation; equal single-bit marginals do not suffice. The [complete syndrome-law result](https://github.com/TheCosmicPattern/Rubicon/blob/main/CHECKED.md#what-the-complete-syndrome-distribution-identifies-about-independent-faults) identifies precisely which independent priors can be distinguished if all right-hand sides of such a check system are read. For how Boolean parity/exclusion cleaves and unattained cells sit alongside the other retained-kernel boundaries across the workshop, see the [Atlas primordial-cleave compass](https://github.com/TheCosmicPattern/TheCosmicPattern/blob/main/ATLAS.md#navigating-across-charts-chains-and-primordial-cleaves).


## How many accepted witnesses survive a joint change?

Let $U$ be the span of the changes to be allowed together. A witness survives if its entire translate by $U$ is accepted. When the accepted set is a single affine cell $a+V$, every witness survives if $U\subseteq V$ and none otherwise. With disjoint cells $C_i=a_i+V_i$ that shortcut fails. For example the two singleton cells of one bit exchange under a flip.

For any finite set $D$ of binary changes containing zero, the exact number surviving all changes in $D$ is

$$
\sum_{j:D\to I}\left|\bigcap_{d\in D}(C_{j(d)}+d)\right|.
$$

Every survivor specifies exactly one cell at each change. Conversely each nonempty intersection contributes $2^{\dim\bigcap_d V_{j(d)}}$ witnesses by solving the stacked affine equations. Taking $D=U$ gives the joint answer. This can have exponentially many terms. For a subgroup $U$, an independent check is divisibility by $|U|$, since survivors are whole cosets.

For a single change $d$, denote the count by $N(d)$. For distinct accepted witnesses the displacement fixes their ordered pair once the first is specified. Thus $\sum_d N(d)=|C|^2$ for $C=\bigcup C_i$, including identical pairs at zero. The two functions with accepted sets $\{00,01\}$ and $\{00,11\}$ have equal counts but $N(01)$ equals two and zero respectively. [The update-law example](https://github.com/TheCosmicPattern/yang-mills/blob/main/SCENE.md#which-update-law-produced-the-same-equilibrium) asks the converse question of recovering the changes themselves.

### Return the update law to the witness count

Use a uniform input and independently choose the set $S$ of positions to refresh with fresh fair bits, as in the [labelled spectrum calculation](https://github.com/TheCosmicPattern/yang-mills/blob/main/SCENE.md#which-update-law-produced-the-same-equilibrium). For the acceptance indicator $f$ put $\widehat f(A)=2^{-n}\sum_x f(x)(-1)^{A\cdot x}$. The probability that both the old and new inputs are accepted is exactly

$$
2^{-n}\mathbb E_S\left[2^{-|S|}\sum_{d\subseteq S}N(d)\right]
=\sum_A\Pr(A\cap S=\varnothing)\widehat f(A)^2 .
$$

Given $S$ the flip mask is uniform on its subsets, giving the left side. On the right, expand both copies of $f$. Orthogonality removes unequal characters and each character touched by a refreshed bit has conditional mean zero. Each affine cell contributes $2^{\dim V_i-n}(-1)^{A\cdot a_i}$ to $\widehat f(A)$ when $A$ annihilates $V_i$ and zero otherwise. Sum the cell contributions **before** squaring. The cross terms are precisely what independent cell survival drops.

For the accepted set $\{00,11\}$, refreshing exactly one uniformly gives joint acceptance $1/4$. Refreshing both or neither with equal probability gives $3/8$. These update laws have identical gaps and each input separately is uniform.


### Which witnesses read the law?

Choose the witness predicate of even parity on a nonempty labelled subset $A$. Its indicator is half the sum of the constant and that parity character. Hence the joint acceptance probability is $(1+\lambda_A)/4$. Recover every nonempty labelled coefficient by multiplying by four and subtracting one. The empty coefficient is one. The [inverse subset formula and matching lower bound](https://github.com/TheCosmicPattern/yang-mills/blob/main/SCENE.md#can-the-choice-of-a-later-reading-save-an-experiment) now apply. Every individual predicate accepts exactly half of all inputs. The distinguishing information resides in the transition between its two uses. This counts exact probability readings, without a sampling or circuit complexity claim.
