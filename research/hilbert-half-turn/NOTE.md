# Weight-2 Hilbert Eisenstein series on the half-turn about ρ

*Working note, 30 November 2026.* [Interactive table and source logs](index.html#samples)

## Setting

Write K = ℚ(√D) with positive squarefree radicand D and discriminant d. The experiment uses the normalized parallel-weight-2 Hilbert Eisenstein series for SL₂(𝒪_K),

    E_K(z₁,z₂) = 1 + (4/ζ_K(−1)) Σ σ₁((ν)𝔡) exp(2πi(νz₁ + ν′z₂)),

where ν runs over the totally positive elements of the inverse different. The graph C of M(z) = (z−2)/(2z−1) has equation 2z₁z₂ − z₁ − z₂ + 2 = 0. The matrix M = [[1,−2],[2,−1]] represents the hyperbolic half-turn about ρ = (1+i√3)/2. The restriction in the common upper-half-plane coordinate is g_D(z) = E_K(z,Mz). On the diagonal E_K(z,z) = E₄(z), so every restriction vanishes at ρ.

M² = −3I. Swapping the arguments of E_K fixes the series. With f_D(z) = g_D(z)/(2z−1)² this gives (f_D |₄ M)(z) = 9 f_D(Mz)/(2z−1)⁴ = f_D(z). The mean of the four-point numerical checks should therefore be close to +1 in each of the three fields tested. A full level-3 transformation law remains unestablished. [Four-point sign check](fricke2.py)

## What the calculations test

The kernel uses Siegel’s finite sum for ζ_K(−1), checks the diagonal against E₄, and checks inversion off the diagonal. The double-precision scan keeps terms of trace at most 15. A separate 30-digit implementation for D = 2, 3, 5 and 13 keeps terms of trace at most 18. The saved matrix scans cover 14 radicands. The sampled ratio table covers 19 including the reference. [Double-precision source](scan.py) · [30-digit source](rings.py) · [Inversion check](scheck.py)

**Near-zero fields.** For d = 8 (√2), the rerun of the 30-digit probe gives four absolute residuals, 4.41 × 10⁻²⁹, 1.20 × 10⁻²⁴, 4.13 × 10⁻³¹ and 6.18 × 10⁻²⁷, in script order. It excludes one point by its height cutoff. For d = 24 (√6), the maximum of |g₆| at the three ratio points below is approximately 3.3 × 10⁻¹⁶ in double precision. The saved scan flags two matrix representatives of trace 0 and determinant 3 for each field. A hit requires residuals below 10⁻⁹ at all retained points with at least two retained. Whether either restriction vanishes identically along C is open. [Four-point probe](hzcurve.py) · [Scan results](scan1.log)

**Sampled ratios.** The saved ratio runs take r_D(z) = Re(g_D(z)/g₅(z)) at z = 0.60 + 0.95i, 0.44 + 1.02i and 0.52 + 0.99i. For √3 the mean is 0.555555658 and the maximum minus minimum is 6.9 × 10⁻⁷. In the wider five-point evaluation the complex ratio at 0.25 + 1.60i is approximately 0.5550435 − 0.0024077i. These figures are finite-sum observations at chosen points. Numerical cancellation near ρ and the Fourier cutoff matter. [Three-point code](lam2.py) · [Five-point code](lam.py) · [Run A](lamA.log) · [Run B](lamB.log) · [Run C](lamC.log)

**Rounded table.** For each tested field the displayed X(d) is the nearest integer to 18d²ζ_K(−1) times the sampled mean. For example, multiplying out the printed mean at d = 124 gives 311679.7812, which rounds to 311680. Integrality of an analytic invariant, a cusp interpretation, and a formula explaining these rounded values remain open. [All 19 values](index.html#field-table) · [Fits to the rounded table](fitX2.py)

**Local geometry.** For real δ in z₂ = z₁ + δ, the Euclidean midpoint of the local zero pair has expansion ρ − iδ²/(8 Im ρ) + O(δ⁴) in the four fields tested. The order-three symmetry acts diagonally and implies h(ωw) = ωh(w) on a local zero branch through ρ in disk coordinates. This excludes quadratic and cubic terms. The hyperbolic midpoint consequently has O(δ⁴) displacement. The fourth-order coefficient varies with the field. [Midpoint calculation](midhyp.py) · [Four-field comparison](README.md)

## Why the nonzero restrictions for √3 and √5 cannot be proportional

Assume the usual Hilbert modular transformation law in each field. Write P = [[0,1],[1,0]], which satisfies MP = −PM. Put G₃ = 2I + √3 P and G₅ = 9I + 4√5 P. Each has determinant one and entries in the relevant ring of integers, with MG_D = G′_D M under field conjugation. Thus (G_D,G′_D) preserves C. Its automorphy factor has no zeros on the upper half-plane, so the zero set of g_D is invariant under G_D and its inverse.

Proportional nonzero restrictions would have the same zero set, containing ρ and invariant under both matrices. G₃ and G₅ share eigenvectors. Their expanding eigenvalues u = 2+√3 and v = 9+4√5 generate incommensurable translations on the same axis. Indeed, an equality uᵐ = vⁿ for positive m,n would place the common power in ℚ(√3) ∩ ℚ(√5) = ℚ. Its field norm would be one and the common positive rational would have to be 1, contradicting u,v > 1.

There are therefore integer pairs (m,n) with nonzero m log u + n log v arbitrarily close to zero. The corresponding nonidentity products G₃ᵐG₅ⁿ approach the identity, and their images of ρ are distinct because nontrivial hyperbolic translations have no interior fixed point. Common zeros would accumulate at ρ. The identity theorem would force both restrictions to vanish identically. Multiplication by (2z−1)⁻² preserves their zero sets, so the same obstruction applies to the normalized restrictions. [Background on the Hilbert transformation law](https://arxiv.org/abs/math/0609763)

## Open questions

Does a restriction formula or an additional field-specific symmetry settle the near-vanishing for d = 8 or 24? What explains the close ratios near ρ and the structure of the rounded table? What happens for other discriminants or other CM half-turns?
