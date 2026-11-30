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
Sethares roughness (6 harmonics, lowest note C4) over all three-note chords: the augmented triad is a local hill
(0.84); the nearest valleys form a ring 1.30–1.35 semitones from it, containing the just major and minor triads and
their inversions (0.59–0.66). Lattices settle at the still point (the 1/3 bowl at ρ); consonant chords ring it.
