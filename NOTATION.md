# Notation

- $B_r = \mathbb{F}_2[x_1,\dots,x_r]/(x_i^2 - x_i)$: Boolean function ring on $\mathbb{F}_2^r$.
- $J_r(f)_i = f(\mathbf{1}) + f(\mathbf{1} - e_i)$: first Boolean difference at the all-ones corner.
- $e_0(s)$ ($e_0(0)=0$), $e_1(s)$ ($e_1(0)=1$), $\ell(s) = \sum_{s_i=1} x_i$: normalized monomial, empty-product, and additive sections of $J_r$.
- $\mathcal{K}_f(u,v) = f(u+v) + f(u) + f(v) + f(0)$: Law-2 flat additivity defect over $\mathbb{F}_2$.
- $C_\wedge(f)$: multiplicative complexity (minimum `AND` gates with unlimited `XOR`/`NOT` gates and DAG fanout).
- $\operatorname{ac}(f)$, $\chi_{\mathrm{aff}}(f)$: minimum affine-collapse codimension and minimum affine-partition size.

$k$ counts AND gates of the given DAG. $C_\wedge$ minimizes over DAGs. On $a+U$ evaluate the defect on directions in $U$ after translating by $a$.
