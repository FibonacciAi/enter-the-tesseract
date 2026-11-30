# Every tuning's Tonnetz is a point on the map of all tori

Lay an n-tone equal temperament on the triangular grid (fifths across, major thirds at 60°, the standard "patent"
fifth and third). Notes repeat along a sublattice of index n, so the grid curls into a torus with a definite shape τ.
`edo.py` computes τ (reduced to the fundamental triangle) and the discriminant of the torus for n = 5…72.

- 12-tone: τ = −1/3 + 2i/√3 (mirror-equivalent to +1/3 + 2i/√3), discriminant −432 = −3·12², class number 6.
- Every tuning lands in the hexagonal family: the discriminant is always −3 times a square.
- **61-tone tuning is exactly hexagonal** (τ = ρ, discriminant −3): its six shortest "same note" moves have equal length √61
  and lie 60° apart; e.g. 4 fifths + 5 major thirds = 244 steps = 4 octaves.
- Criterion: with u = third · fifth⁻¹ (mod n), the torus is hexagonal exactly when u² − u + 1 ≡ 0 (mod n).
  Scanning n ≤ 1000 with patent fifths and thirds, 61 is the only one.
