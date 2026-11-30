"""Run the measured-scale comparisons on a local copy of DaMuSc. Requires NumPy."""
import argparse
import csv
import hashlib
import itertools
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

import numpy as np

REVISION = '9a4589b99d229691fbefd99b4174e39814789a16'
HASHES = {
    'measured_scales.csv': 'b697a951f603283eb876a72efda308380c96a8be33cb738bfd79a053b3f4f755',
    'octave_scales.csv': '5d64661a671745706165f99cc0c49cb66975c3ee84ad51be593f456d9aba64d7',
    'theory_scales.csv': '8b0adf43ac516cae9ad9d399709789f71c5a2b7098174ec501b13719a5cc047f',
}
SEED, DRAWS = 741, 50_000
FIFTH = 1200 * np.log2(3/2)


@dataclass
class Scale:
    society: str
    measurement: str
    gaps: np.ndarray


def read_pinned(directory, filename):
    path = directory/'Data'/filename
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASHES[filename]:
        raise ValueError(f'Expected {filename} from DaMuSc {REVISION}')
    with path.open(encoding='utf-8-sig', newline='') as source:
        return list(csv.DictReader(source))


def make_scale(row, key):
    steps = np.array([float(x) for x in row[key].split(';')])
    soc = row['SocID'].strip()
    if not 4 <= len(steps) <= 9 or not np.all(steps > 0) or abs(steps.sum()-1200) > 50:
        return None
    if not soc or soc == 'N/A':
        return None
    return Scale(soc, row['MeasuredID'], steps*1200/steps.sum())


def fifth_error(gaps):
    gaps = np.atleast_2d(gaps)
    notes = np.cumsum(gaps, axis=-1)-gaps
    intervals = (notes[:, :, None]-notes[:, None, :]) % 1200
    return np.min(np.abs(intervals-FIFTH), axis=(1, 2))


def evenness(gaps):
    gaps = np.asarray(gaps)
    return np.sqrt(np.mean((gaps-1200/gaps.shape[-1])**2, axis=-1))


def circular_rms(first, second):
    return np.min([np.sqrt(np.mean((first - np.roll(second, k, axis=-1))**2, axis=-1))
                   for k in range(5)], axis=0)


def uniform_gaps(rng, n, floor):
    return floor + (1200-n*floor)*rng.dirichlet(np.ones(n), DRAWS)


def equal_society_weights(scales):
    # Within each society, each measurement gets equal weight and shares it among its variants.
    variants = Counter((s.society, s.measurement) for s in scales)
    records = Counter(soc for soc, _ in variants)
    return np.array([1/(len(records)*records[s.society]*variants[s.society, s.measurement])
                     for s in scales])


def pentatonic(scales, null_rates):
    by_society = defaultdict(list)
    for scale in scales:
        if len(scale.gaps) == 5:
            by_society[scale.society].append(scale)
    totals = np.zeros(3)
    row_pairs = 0
    pairs = list(itertools.combinations(sorted(by_society), 2))
    for a, b in pairs:
        left, right = by_society[a], by_society[b]
        weights = equal_society_weights(left)[:, None]*equal_society_weights(right)
        x = np.array([s.gaps for s in left])[:, None, :]
        y = np.array([s.gaps for s in right])[None, :, :]
        dist = circular_rms(x, y)
        row_pairs += dist.size
        totals += [(weights*(dist <= limit)).sum() for limit in (25, 50, 75)]
    print('  pentatonic rows/societies/society pairs/cross-society row pairs:',
          sum(map(len, by_society.values())), len(by_society), len(pairs), row_pairs)
    print('  circular RMS within 25/50/75 cents, %:', np.round(100*totals/len(pairs), 2))
    for floor, rates in null_rates.items():
        print('  random pentatonic pairs, floor', floor, 'cents, %:', np.round(100*rates, 2))


def summarize(name, scales, null, pent_null):
    weights = equal_society_weights(scales)
    np.testing.assert_allclose(weights.sum(), 1)
    sizes = [len(s.gaps) for s in scales]
    fifths = np.array([fifth_error(s.gaps).item() for s in scales])
    evens = np.array([evenness(s.gaps) for s in scales])
    print(name, 'rows/measurements/societies:', len(scales), len({s.measurement for s in scales}),
          len({s.society for s in scales}), 'sizes:', sorted(Counter(sizes).items()))
    for limit in (10, 20, 30):
        hit = fifths <= limit
        print(f'  fifth ±{limit}: {hit.sum()}/{len(scales)}; equal-society {100*(hit@weights):.2f}%')
    for floor in (0, 80):
        hit = evens <= [null[n, floor][0] for n in sizes]
        expected = np.array([null[n, floor][1] for n in sizes]) @ weights
        print(f'  floor {floor}: near-even {hit.sum()}/{len(scales)}; equal-society '
              f'{100*(hit@weights):.2f}%; null fifth ±20 {100*expected:.2f}%')
    pentatonic(scales, pent_null)


def main(directory):
    raw = read_pinned(directory, 'measured_scales.csv')
    derived = read_pinned(directory, 'octave_scales.csv')
    theory = read_pinned(directory, 'theory_scales.csv')
    by_id = {row['MeasuredID']:row for row in raw}
    measured_rows = [r for r in derived if r['Theory'] == 'N' and r['MeasuredID']]
    assert all(r['MeasuredID'] in by_id for r in measured_rows)
    primary = [s for row in raw if (s := make_scale(row, 'Intervals')) is not None]
    expanded = [s for row in measured_rows if (s := make_scale(row, 'step_intervals')) is not None]
    print('Pinned inputs: raw measured', len(raw), 'raw theory', len(theory),
          'derived measured', len(measured_rows), 'derived theory', sum(r['Theory']=='Y' for r in derived))
    rng = np.random.default_rng(SEED)
    null = {}
    pent_null = {}
    for floor in (0, 80):
        for n in range(4, 10):
            draws = uniform_gaps(rng, n, floor)
            null[n, floor] = np.quantile(evenness(draws), .10), np.mean(fifth_error(draws) <= 20)
        dist = circular_rms(uniform_gaps(rng, 5, floor), uniform_gaps(rng, 5, floor))
        pent_null[floor] = np.array([np.mean(dist <= limit) for limit in (25, 50, 75)])
    summarize('Raw single-octave measurements', primary, null, pent_null)
    summarize('Published octave extracts with measurement IDs', expanded, null, pent_null)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('damusc', type=Path, help='DaMuSc checkout at '+REVISION)
    main(parser.parse_args().damusc)
