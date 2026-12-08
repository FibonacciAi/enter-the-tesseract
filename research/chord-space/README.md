# Chord space: the flat sibling of the space of tori

Page: https://fibonacciai.github.io/enter-the-tesseract/chords.html

- Three-note chord shapes (gaps around the octave, up to rotation and inversion) form the Euclidean (2, 3, 6) triangle:
  augmented triad (60°, threefold), doubled tritone (90°), unison (30°). The space of tori is the hyperbolic (2, 3, ∞)
  triangle: ρ (60°), i (90°), cusp (0°). Chord orbifolds: Tymoczko, Science 2006.
- `still_points.py`: of all 220 three-note chords, exactly the 24 major and minor triads are one semitone of voice leading
  from an augmented triad; of the 495 four-note chords, exactly the 12 dominant and 12 half-diminished sevenths are one
  semitone from a diminished seventh.
- `consonance_evenness.py`: among just triads with three different notes, simpler ratios are closer to even
  (Spearman +0.51 for the 20 simplest, p = 0.02; +0.16 for 200, p = 0.02). 4:5:6 is 1.30 semitones from even; 4.3% of
  random triads are at least that even. Including octave doublings removes the effect (they sit on the mirrors).

## Measured tunings and an independent roughness model

[Results, exact metrics, sensitivity, and source revisions](checks.html). At middle C the averaged center is a hill in the original roughness model and a shallow bowl in the Hutchinson–Knopoff calculation. Six outer minima remain near just major and minor in both averaged maps. The primary DaMuSc sample contains 163 single-octave measurements from 33 society IDs. Exactly 159 include some pair within 20 cents of a just fifth.

## Across traditions (`scales.py`; approximate standard cents, real instruments vary)
Every scale in this hand-entered set contains an interval within 20 cents of a 702-cent fifth. Most are strongly near-even against random scales of the same size
(slendro top 0.01%, Thai 7-equal perfect, maqam Rast top 0.5%, Chinese pentatonic top 4%, Japanese yo / Ethiopian
tizita top 6%); some are deliberately uneven (pelog, Hijaz, Bhairav, harmonic minor, Japanese in).
The yo and tizita entries contain identical interval patterns up to a change of starting note, which guarantees their exact match. The Chinese pentatonic entry also aligns within 5 cents RMS. Slendro lies 28–39 cents from those entries (random five-note pairs: median 127, 5th percentile 58). These comparisons describe the chosen inputs.

## Consonance landscape (`landscape.py`)
The model fixes the bass at 261.63 Hz and sums pairwise roughness over six harmonics per note, with amplitudes decaying by a factor of 0.88. Ordered octave gaps are sampled in 0.1-semitone increments. The augmented triad scores 0.842, above root-position 12-TET major (0.683) and minor (0.707). Adjacent grid points score both higher and lower.

Using the script’s eight-neighbor test and 0.8-semitone boundary exclusion, the closest minimum to (4,4,4) lies at (3.9,3.9,4.2), distance 0.245. Six further minima cluster at distances 1.296–1.349, near just major/minor voicings. Distance here is Euclidean distance between ordered gap triples. These radii describe discrete minima for this register and spectrum.

### Averaging the three bass voicings

For ordered gaps (a,b,c), score pitches (0,a,a+b) above 261.63 Hz. The averaged map also scores (b,c,a) and (c,a,b), returning the bass to 261.63 Hz each time. A 120° rotation cycles the three scores, so their mean has threefold symmetry. In orthonormal coordinates on the gap plane, that symmetry forces zero slope and equal second derivatives along all directions at a smooth center. The sign comes from the roughness calculation. Higher-order terms can have three lobes.

At augmented the averaged roughness is 0.841637. Both principal curvatures are −0.695770 in roughness units per squared gap semitone. The fixed-bass score has a nonzero slope there. The first dip along a ray from the averaged center occurs at radii from 0.168 to 0.335 in a 360-direction scan. The shortest gap-plane distance to a partial coincidence is 0.167622. One gap narrows from four semitones to the just major third, a change of 13.686 cents. These measurements give a scale to the hill without assuming that it has one diameter.

The three rotations of the stacked just thirds give inner dips at radius 0.335244. Three prominent higher peaks occur near radius 0.581536 (mean score 0.885194). All six permutations of the just major intervals give local minima at radius 1.300636, with mean roughness 0.628857 for major and 0.628470 for minor. The script checks positive outward slopes at 720 angles and refines each outer minimum from an offset starting point. Individual bass voicings have different depths.

At the hexagonal torus ρ, the Force view uses the lattice energy W = −log(√y |η(τ)|²). Here the second derivative has the opposite sign. In the ordinary real and imaginary coordinates of τ, its two eigenvalues at ρ are +1/3. In fact log|η| is harmonic and the Euclidean Laplacian of W is 1/(2y²). At y = √3/2 the trace is 2/3, and the threefold symmetry splits it equally. The two models share local rotational symmetry. Their curvatures have different physical units. The lattice statement concerns the triangular minimizer among lattice configurations. [Force implementation](../../tori.html) · [Sandier & Serfaty](https://doi.org/10.1007/s00220-012-1508-x)

### Recognizing a voicing across registers

The acoustic experiment asks whether the shape around a local minimum identifies it after the bass moves by an octave. It is a musical analogy to the representation-transfer question. [Cheng et al., Plato’s Key](https://hazyresearch.stanford.edu/blog/2026-11-25-platos-key)

Take the six just major/minor voicings at C4. Sample 24 equally spaced directions around each, with a common radius of 0.10 gap semitone. Subtract each center’s roughness and normalize its 24 changes to unit length. Shuffle the target rows (seed 741). The matcher receives the numerical profiles without chord names, gap coordinates or center scores. Compare C4 to C3 and C5. Report individual Euclidean nearest matches and the minimum-cost one-to-one assignment over all 720 permutations. Where orientation is unknown, minimize each pair’s distance over the 24 circular shifts. Any total within 1e−9 of the best is treated as tied.

With fixed bass and shared probe directions, individual matches recover 5/6 at C3 and 6/6 at C5. Matching the whole set recovers all six uniquely in both registers, including with unknown orientation. Combining bass averaging with unknown orientation gives exactly 36 tied assignments, all preserving major versus minor. Each of the three major inversions can be permuted, as can each of the three minor inversions (3! × 3!). Repeating the set comparison at radii 0.05 and 0.20 gives the same result. Ranking the original fixed-bass center scores already recovers all six for these registers. This neighborhood test isolates information that remains after discarding that score. Its inputs are computed partials rather than recorded performances or listener judgments.

Run `python research/chord-space/landscape_symmetry.py` from the repository root with NumPy and SciPy. Add `--figure chord-valleys.png` to regenerate the comparison figure with Matplotlib. The script uses the original roughness kernel, checks its batched sums against the reference function, and prints the geometry and matching results.
