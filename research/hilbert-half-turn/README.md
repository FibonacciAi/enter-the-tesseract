# The golden kaleidoscope: where ρ goes when you leave the diagonal

The next rung above the space of tori replaces ℤ by ℤ[φ] (the ring of the golden ratio). Its space is H × H modulo
SL₂(ℤ[φ]) (the Hilbert modular surface of Q(√5)). The simplest object on it is the weight-2 Hilbert Eisenstein series
E(z₁, z₂) = 1 + 120 Σ σ₁((ν)𝔡) e^{2πi(ν z₁ + ν′ z₂)}, ν ≫ 0 in the inverse different (`hilbert.py`, 235 terms, traces ≤ 14).

**Calibration.** On the diagonal z₁ = z₂ it must restrict to the weight-4 form E₄. It does, to 15 digits at every test
point, and vanishes at ρ (|E| ≈ 10⁻¹⁶): the hexagonal point (j = 0, Bitcoin's curve) is where the golden form is zero.

**Measurement.** Move off the diagonal, z₂ = z₁ + δ, and track the zero (Newton's method):
- sideways (real δ): Re z₁ = ½ − δ/2 exactly, so the midpoint stays on the mirror Re = ½ (forced by the swap-and-reflect symmetry);
- the Euclidean midpoint moves as ρ + c δ² with c = −0.144337567297 i, equal to −i√3/12 = −i/(8 Im ρ) to 12 digits (`cconst.py`).

**Explanation, then a confirmed prediction.** δ²/(8y) is exactly how far the hyperbolic midpoint of two points at height y
sits above their Euclidean midpoint, so the measurement says the *hyperbolic* midpoint of the zero pair stays at ρ.
Reason: the order-3 rotation about ρ acts on both copies at once; in disk coordinates around ρ the zero curve
w₂ = f(w₁) must satisfy f(ωw) = ω f(w), which forbids a w² term, so the first deviation is order 4.
Prediction: the hyperbolic midpoint drifts like δ⁴. Measured (`midhyp.py`): drift/δ⁴ = 0.0538, 0.0539, 0.0543, 0.0563
for δ = 0.05, 0.1, 0.2, 0.4. Confirmed.

Status: a clean, checked computation with a symmetry explanation. The ingredients are standard (Hilbert modular forms,
restriction to the diagonal); the specific statement about the zero at ρ was found here by measurement and not yet
checked against the literature.

## Four rings (`rings.py`): the law holds; √2 is special

Weight-2 Hilbert Eisenstein series over Q(√D), D = 5, 2, 3, 13 (all class number 1), each calibrated against E₄ on the
diagonal to 10⁻³² (this also checks ζ_K(−1) = 1/30, 1/12, 1/6, 1/6).

| ring | c (prediction −0.14433756729741 i) | hyperbolic-midpoint drift / δ⁴ |
|---|---|---|
| ℤ[(1+√5)/2] | −0.14433756729732 i | 0.0539 |
| ℤ[√3] | −0.14433756729736 i | 0.0300 |
| ℤ[(1+√13)/2] | −0.1443375672974 i | 0.00053 |
| ℤ[√2] | −0.1443375672974 i | **0 (to 22 digits, for δ up to 0.9)** |

The δ² law is ring-independent (pure geometry), as predicted; the δ⁴ coefficient depends on the ring.

**The √2 observation.** For ℤ[√2] the computed zero pairs agree with symmetry about ρ at the tested displacements, z₂ = M(z₁) with
M(z) = (z − 2)/(2z − 1), the hyperbolic half-turn about ρ (M∘M = id, fixed point ρ). Testing far from ρ (`hzcurve.py`,
`hzscan.py`): |E(z, M(z))| = 4.13 × 10⁻³¹ to 1.20 × 10⁻²⁴ for the four retained points over ℤ[√2], against 0.0005 to 0.9 for √3, √5, √13 on the same curve, and ≈ 1.45
on the graph of the half-turn about i for all four. The ℤ[√2] series passes the inversion check
E(−1/z₁, −1/z₂) = z₁²z₂²E(z₁, z₂) off the diagonal to 10⁻²⁸ (`scheck.py`), providing an off-diagonal check of the coefficients.

**Open question.** Does the weight-2 series for Q(√2) vanish on the entire graph of M? For Q(√2) the graph lies in T₆. Its equation is 2z₁z₂ − z₁ − z₂ + 2 = 0. In the discriminant-8 Hirzebruch–Zagier equation this gives a = b = 1 and λ = −√2. The observed near-vanishing for Q(√6), of field discriminant 24, also remains open. The √6 evidence here uses the double-precision kernel.

The √3 and √5 restrictions have close ratios at three sample points. The standard Hilbert transformation law rules out exact proportionality of these nonzero functions in the common z coordinate. The table X(d) rounds a statistic of those sample ratios. [Inspect the 19 fields](index.html#samples) · [Transformation-law argument](NOTE.md#why-the-nonzero-restrictions-for-3-and-5-cannot-be-proportional)
