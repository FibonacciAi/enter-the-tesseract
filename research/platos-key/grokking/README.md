# Plato's key on grokking networks

Training: `plato.py` (modes add / mu / mod3, one seed per run), evaluation: `plato_eval.py`, results: `plato.json`.

## Plato's key on these networks (`plato.py`, `plato_run.sh`, `plato_eval.py`, `plato.json`)

Assumption tested: independently trained networks differ by one rotation (Procrustes, fit on half the items, nearest-neighbour
retrieval on the held-out half; shuffled-pair control).

| Pair | Held-out retrieval | Shuffled | Chance |
|---|---|---|---|
| clock nets, seeds 1–2 / 1–3 / 2–3 (all 100 % on the task) | 0.008 / 0.021 / 0.000 | ~0.025 | 0.020 |
| same, after the best relabelling n → a·n mod 97 (best of 96, so selection-biased) | 0.33 / 0.13 / 0.20 | | 0.020 |
| μ nets (memorise, 49 % held-out) | **1.000** | 0.016 | 0.020 |
| n mod 3 nets (99.8 % held-out) | 0.41 | 0.020 | 0.020 |

Findings, against the naive prediction:
1. Networks that grokked the same symmetry are **not** one rotation apart: each seed picks a different set of Fourier
   frequencies (e.g. {9,14,22,33,34,40} vs {2,12,22,23,30,39}), and (by Schur, no intertwiner between inequivalent irreducibles) different frequencies cannot be rotated into
   each other (Schur). The freedom is rotation *within* each frequency plus *which* frequencies; an automorphism of Z/97
   (n → a·n, which multiplies every frequency by a⁻¹) recovers part of the gap.
2. Networks that only memorised μ align **perfectly**: both hidden layers still encode the 16 input digits, so a linear map
   matches them exactly. The mod-3 networks discard more of the input and align less.
So one-rotation alignment measures shared information about the input, not shared understanding. A good alignment between
two models is evidence that they keep the same information, which can be the raw input itself.
