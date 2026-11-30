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

## Across traditions (`scales.py`; approximate standard cents, real instruments vary)
Every scale tested contains a perfect fifth. Most are strongly near-even against random scales of the same size
(slendro top 0.01%, Thai 7-equal perfect, maqam Rast top 0.5%, Chinese pentatonic top 4%, Japanese yo / Ethiopian
tizita top 6%); some are deliberately uneven (pelog, Hijaz, Bhairav, harmonic minor, Japanese in).
"Plato's key" in music: Chinese pentatonic, Japanese yo and Ethiopian tizita are one layout up to mode rotation
(0–5 cents rms); slendro is that layout pulled toward even (28–39 cents; random 5-note pairs: median 127, 5th pct 58).

## Consonance landscape (`landscape.py`)
The model fixes the bass at 261.63 Hz and sums pairwise roughness over six harmonics per note, with amplitudes decaying by a factor of 0.88. Ordered octave gaps are sampled in 0.1-semitone increments. The augmented triad scores 0.842, above root-position 12-TET major (0.683) and minor (0.707). Adjacent grid points score both higher and lower.

Using the script’s eight-neighbor test and 0.8-semitone boundary exclusion, the closest minimum to (4,4,4) lies at (3.9,3.9,4.2), distance 0.245. Six further minima cluster at distances 1.296–1.349, near just major/minor voicings. Distance here is Euclidean distance between ordered gap triples. These radii describe discrete minima for this register and spectrum.
