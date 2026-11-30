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

## The torus is made of commas (`commas.py`)

The two shortest "same note" moves of each tuning are the commas it tempers out, and they reproduce standard
temperament theory: 12-tone 81/80 and 128/125; 19-tone 81/80 and 3125/3072; 31-tone 81/80 and 393216/390625;
53-tone 15625/15552 and 32805/32768; 61-tone 20000/19683 and 1990656/1953125. A tuning's point on the map is the
shape of its pair of commas. Nearest to hexagonal after 61: 65-tone (hyperbolic distance 0.143 from ρ).

Chance check: if the third were a random multiple of the fifth, the expected number of exactly hexagonal tunings up to
1000 is 1.97; one is found. So 61 is a real but accidental hit, not a law.
