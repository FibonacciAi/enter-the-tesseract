"""Compare the existing chord model with published Hutchinson–Knopoff roughness.

Run beside landscape_symmetry.py. Inputs, references and units are in checks.html.
"""
import numpy as np
from scipy.optimize import minimize

from landscape_symmetry import (
    AMPLITUDES, BASIS, CENTER, HARMONICS, I, J, LANDMARKS, MIDDLE_C,
    cyclic_mean, derivatives, fixed,
)


def hk_fixed(gaps, bass=MIDDLE_C):
    """Eqs. 5 and 7 and the original interference curve in Marjieh et al. (2024)."""
    triples = np.asarray(gaps)
    rows = triples.reshape(-1, 3)
    scores = np.empty(len(rows))
    weights = AMPLITUDES[I] * AMPLITUDES[J] / np.sum(AMPLITUDES**2)
    for start in range(0, len(rows), 384):
        group = rows[start:start+384]
        pitches = np.column_stack((np.zeros(len(group)), group[:, 0], group[:, :2].sum(1)))
        spectrum = (bass * 2**(pitches[:, :, None]/12) * HARMONICS).reshape(len(group), -1)
        lower, upper = spectrum[:, I], spectrum[:, J]
        bandwidth = 1.72 * ((lower + upper)/2)**0.65
        distance = 4 * np.abs(upper - lower) / bandwidth
        dissonance = (distance * np.exp(1-distance))**2
        scores[start:start+len(group)] = np.sum(dissonance * weights, axis=1)
    return scores.reshape(triples.shape[:-1])


def hk_average(gaps, bass=MIDDLE_C):
    return sum(hk_fixed(np.roll(gaps, i, axis=-1), bass) for i in range(3)) / 3


def grid_minima(model):
    # Match the reference 0.1 grid and its eight neighbors in the two free gaps.
    a, b = np.indices((121, 121))
    c = 120-a-b
    valid = c >= 0
    interior = np.minimum(np.minimum(a, b), c) >= 8
    gaps = np.stack((a, b, c), axis=-1)/10
    scores = np.full(a.shape, np.inf)
    scores[valid] = model(gaps[valid])
    minima = interior.copy()
    for da in (-1, 0, 1):
        for db in (-1, 0, 1):
            if da or db:
                minima &= scores <= np.roll(scores, (da, db), axis=(0, 1))
    found = gaps[minima]
    return found[np.argsort(np.linalg.norm(found-CENTER, axis=1))]


def refine(model, start):
    field = lambda xy: model(CENTER + xy @ BASIS)
    xy = (start-CENTER) @ BASIS.T
    simplex = xy + np.array([[0, 0], [.006, 0], [0, .006]])
    result = minimize(field, xy, method='Nelder-Mead',
                      options={'initial_simplex': simplex, 'xatol': 1e-9, 'fatol': 1e-13})
    if not result.success:
        raise RuntimeError(result.message)
    return CENTER + result.x @ BASIS


def main():
    for name, model in [('reference fixed', fixed), ('reference mean', cyclic_mean),
                        ('HK fixed', hk_fixed), ('HK mean', hk_average)]:
        grad, curv = derivatives(lambda xy: model(CENTER+xy@BASIS), 0.0001)
        minima = grid_minima(model)
        near = refine(model, minima[0])
        print(f'{name}: augmented={model(CENTER):.7f} slope={np.linalg.norm(grad):.7f} '
              f'curvatures={curv.round(6)}')
        print(f'  eight-neighbor grid minima={len(minima)}, nearest={minima[0]}, '
              f'r={np.linalg.norm(minima[0]-CENTER):.6f}; refinement from that seed '
              f'{near.round(5)}, r={np.linalg.norm(near-CENTER):.6f}')
        print(f'  major, minor, doubled fifth (12-TET) = '
              f'{model([4,3,5]):.6f}, {model([3,4,5]):.6f}, {model([0,7,5]):.6f}')
        if name.startswith('HK'):
            optimized = np.array([refine(model, v) for v in LANDMARKS])
            print('  continuous radii from six just-major/minor seeds:',
                  np.round(np.linalg.norm(optimized-CENTER, axis=1), 5))
            print('  displacement from each exact just voicing:',
                  np.round(np.linalg.norm(optimized-LANDMARKS, axis=1), 5))
    for bass in [MIDDLE_C/2, MIDDLE_C, MIDDLE_C*2]:
        _, curv = derivatives(lambda xy: hk_average(CENTER+xy@BASIS, bass), .0002)
        print(f'HK averaged center, bass {bass:.3f} Hz: curvatures {curv.round(6)}')


if __name__ == '__main__':
    main()
