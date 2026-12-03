# Which characters of the multiplicative group does each grokked network carry in its answer representation?
# For every character order d dividing 96 (d = 2: is z a square; d = 3: is z a cube; ...), test whether "z is a d-th power"
# is linearly readable from 8 dimensions of the answer representation on held-out quotients, against shuffled labels.
import sys, glob, numpy as np
sys.argv = ['x']; exec(open('analyze.py').read().split('if __name__')[0])
def cv(Y, y, reps=40, seed=0):
    r = np.random.RandomState(seed); acc = []
    for _ in range(reps):
        p = r.permutation(96); tr, te = p[:64], p[64:]; w = np.linalg.lstsq(np.c_[Y[tr], np.ones(64)], y[tr], rcond=None)[0]
        acc.append((np.sign(np.c_[Y[te], np.ones(32)] @ w) == y[te]).mean())
    return float(np.mean(acc))
for f in sorted(glob.glob('model_*.pt')):
    m = load(f); E, Z, acc = reps(m); Y = pca(Z[1:], 8); kz, pz = freqs(Z, top=4)
    row = []
    for d in (2, 3, 4, 8, 16, 32):
        y = np.array([1. if pow(z, 96 // d, 97) == 1 else -1. for z in range(1, 97)]); base = max((y == 1).mean(), (y == -1).mean())
        row.append(f"{d}th power {cv(Y, y):.2f} (base {base:.2f})")
    print(f"{f[6:-3]:>45s} acc {acc:.3f} key freqs {sorted(int(x) for x in kz)} orders {[96 // int(np.gcd(int(x), 96)) for x in kz]}\n    " + " | ".join(row))
