# Weight-2 Hilbert Eisenstein series on the half-turn about ρ

*Working note, 30 Nov 2026. Numerical; written for a specialist to check. Code and logs in this folder.*

## Setting
For a real quadratic field K = Q(√D) of class number 1 with discriminant d, let E_K be the parallel-weight-2 Hilbert
Eisenstein series for SL₂(O_K),
E_K(z₁, z₂) = 1 + (4/ζ_K(−1)) Σ_{ν ∈ 𝔡⁻¹, ν ≫ 0} σ₁((ν)𝔡) e^{2πi(νz₁ + ν′z₂)}.
Let M = [[1, −2], [2, −1]] (det 3, trace 0). M is the hyperbolic half-turn about ρ = e^{πi/3}: M∘M = id, fixed point ρ.
Its graph C = {(z, Mz)} satisfies 2z₁z₂ − z₁ − z₂ + 2 = 0, a Hirzebruch–Zagier curve (for D = 2 it lies in T₆).

## Checks on the computation
For each of the 19 fields D ∈ {2, 3, 5, 6, 7, 11, 13, 14, 17, 19, 21, 22, 23, 29, 31, 33, 37, 38, 41}:
ζ_K(−1) from Siegel's formula ζ_K(−1) = (1/60) Σ_{b² < d, b ≡ d (2)} σ₁((d − b²)/4); restriction to the diagonal equals E₄
(to 10⁻¹⁶ in double precision, 10⁻³² in 30-digit runs for D = 2, 3, 5, 13); E_K(−1/z₁, −1/z₂) = z₁²z₂²E_K(z₁, z₂) off the
diagonal (10⁻¹⁶, and 10⁻²⁸ in 30 digits for D = 2).

## Observations
1. **Zero at ρ moves off the diagonal by a universal law.** Along z₂ = z₁ + δ the zero of E_K near (ρ, ρ) has Euclidean
   midpoint ρ − i δ²/(8 Im ρ) + O(δ⁴) in all four fields tested (12 digits), i.e. its hyperbolic midpoint stays at ρ to
   order δ⁴. Explanation: the order-3 rotation about ρ acts diagonally; in disk coordinates the zero curve w₂ = f(w₁)
   satisfies f(ωw) = ωf(w), which forbids the w² term. The δ⁴ coefficient depends on the field.
2. **Proportional restrictions (numerical).** g_D(z) := E_K(z, Mz) is, for every field, a constant multiple λ(D) of one
   universal function (ratios constant along C to 10⁻⁷). Correction (30 Nov): the normalised restriction
   f(z) = E_K(z, Mz)(2z−1)⁻² is *invariant* under the weight-4 action of M, sign +1, not −1 (`fricke2.py`, 10⁻¹⁰ in three
   fields): M² = −3I, applying M swaps the arguments and the squared weight factors cancel the minus sign. The
   proportionality would follow if the restrictions lie in the one-dimensional Fricke-+1 space of weight-4 level-3
   forms, but level-3 modularity is not proved here. All restrictions vanish at ρ because (ρ, ρ) ∈ C and E₄(ρ) = 0.
3. **Near-vanishing for discriminants 8 and 24.** |E_K(z, Mz)| below 10⁻²⁴ at the tested points for Q(√2) (30-digit
   runs), against 0.0005 to 0.9 for the other fields on the same curve and ≈ 1.45 for all fields on the graph of the
   half-turn about i. In a scan of integer matrices with entries |·| ≤ 4 and det ≤ 12 (coverage incomplete: curves whose
   test points dip below Im 0.45 were skipped), no other field vanished on any curve.
4. **An integer invariant.** X(d) := 6 ζ_K(−1) · 3d² · λ(D)/λ(5) is an integer for all 19 fields (within 10⁻⁴):
   d: 5→15, 8→0, 12→240, 13→−5, 17→390, 21→1110, 24→0, 28→3520, 29→1425, 33→4050, 37→2615, 41→11160, 44→5520,
   56→30720, 76→83920, 88→112640, 92→150720, 124→311680, 152→706560.

## Open questions for a specialist
- Is the vanishing of E_K on the half-turn curve for Q(√2) and Q(√6) known (e.g. a consequence of the Hirzebruch–Zagier
  restriction formula or of a symmetry of the Hilbert modular group for these fields)?
- What is the closed form of X(d)? It should be the constant term of the restricted form at a cusp of C, presumably a
  twisted divisor sum or an L-value of Q(√d, √−3).
- Do other fields beyond D ≤ 41, or other CM half-turns, give more zeros?
