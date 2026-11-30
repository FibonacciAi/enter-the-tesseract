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
