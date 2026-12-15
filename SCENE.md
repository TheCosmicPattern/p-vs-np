# Scene-as-Carrier Audit — P versus NP

- **Native Scene:** The Boolean quotient ring $B_r = \mathbb{F}_2[x_1,\dots,x_r]/(x_i^2 - x_i)$, shared Boolean circuit DAGs over $\{\mathrm{XOR}, \mathrm{AND}, 1\}$, the Law-2 flat additivity defect $\mathcal{K}_f(u,v) = f(u+v)+f(u)+f(v)+f(0)$, and the exact quantified Cook witness fold $\mathrm{SAT}_n(x) = 1 + \prod_w (1 + V_n(x,w))$.
- **Retired Carriers:** Fixed rank-3 `[7,4,3]` Hamming charts treated as asymptotic hardness proxies, linear section 2-cocycles $\kappa_0(s,t)$ treated as section-independent lower bounds (refuted by `Theorem 1(c)` additive gauge $\ell$), and uncoupled early-forget existential elimination.

| Admissible Scene | Reading / Operator | Target | Preserved Offset / Law | Explicit Failing Twin |
| :--- | :--- | :--- | :--- | :--- |
| Boolean ring $B_r$ | First differences $J_r(f)$ + section $e_0$ | Lossless residual $N_0(f)$ | Bijection, $C(N_0) \le c\,C(f) + O(r)$, origin coboundary $\mathbf{1}_{\{s=0\}}$ (`Thm 1`) | Additive gauge $\ell$ kills linear defects; `U59` $J_2=(0,0)$ collision (`P1, P4`) |
| Shared DAGs with $k$ `AND` gates | Law-2 defect $\mathcal{K}_f(u,v)$ | Multiplicative complexity $C_\wedge(f)$ | $2^k$-piece affine partition, $C_\wedge \ge \operatorname{ac}(f)$ (`Thm 2`) | `PARITY_6` ($\mathcal{K} \equiv 0$, $C_\wedge = 0$), `OR_6` ($J_6 = 0$) (`P2`) |
| Cook witness fold `(T.10)` | Topological `AND`-gate branching | Deterministic SAT / UNSAT | Exact $O(2^{\min(m, C_\wedge)}\operatorname{poly})$ contraction (`Thm 3`) | Early-forget shared-witness elimination (`P3, P4`) |
| Boolean curvature & group programs | $\Delta^2, \Delta^3$, $t$-marginals, $[G,G]$ | Curvature dissolution & non-solvability | $\Delta^2=0$ (XOR) $\to \Delta^3=0$ (Dickson $\le n/2$) $\to \Delta^3=1$ (3-SAT); $\|\delta\|_1 \ge 2^{t+1}$; $[A_5,A_5]=A_5$ | Non-functional CNF fiber `000`/`100` (`dist 1` vs `2`); solvable $D_3$ collapses (`P5`) |
| 10-interrogative omitted-relation SAT scene | Polarized lift $\iota(x)=(x,\bar{x})$, $D_4$ gate orbits, Reiter dual packing | Zero-hallucination closure & Law-4 distance | $0$ polarized hallucinations vs $4^k+1$ unpolarized; $0$ pairs / $64$ triples / $10$ $D_4$ orbits; dual size-$4$ packings; $\operatorname{dist}^2=3$ | Unpolarized Horn hallucinates $(4/3)^k$ exponential phantoms (`P6`) |
| Subcircuit DAG complex $K_n$ | Rewrite-invariant potential $I_n$ | Uniform circuit lower bound | $|C_n| \ge L(n)/B(n) - O(r)$ (`Prop. 4`) | Tracked `open` in `THEOREM_DAG.json` (`LTX-0`, BGS/RR/AW audit) |
