# Pairwise comparison of grokked division networks at the answer representation (multiplicative group Z/96):
# frequency sets, orders, symmetry class, the Schur ceiling, and the measured alignment (one rotation; best relabelling).
import sys, glob, itertools, numpy as np
from math import gcd
sys.argv = ['x']; exec(open('analyze.py').read().split('if __name__')[0])
canon = lambda f: min(int(f) % 96, (-int(f)) % 96); order = lambda f: 96 // gcd(int(f), 96)
def spec(X):   # power per merged frequency class 1..48 (residues ordered by discrete log)
    Y = X[byk] - X[byk].mean(0); F = np.fft.fft(Y, axis=0); pw = (np.abs(F) ** 2).sum(1); out = np.zeros(49)
    for f in range(1, 96): out[canon(f)] += pw[f]
    return out / out.sum()
def keyset(p, share=0.9):
    o = np.argsort(p)[::-1]; c = np.cumsum(p[o]); return tuple(sorted(int(f) for f in o[:int(np.searchsorted(c, share)) + 1]))
def relabel(X, u): return X[[0] + [pow(n, u, P) for n in range(1, P)]]       # row n of the result = row n^u of X
def heldout_r2(A, B, splits=40, lam=1e-3):
    r = np.random.RandomState(0); out = []
    for _ in range(splits):
        p = r.permutation(np.arange(1, P)); tr, te = p[:64], p[64:]
        At = np.c_[A[tr], np.ones(64)]; W = np.linalg.solve(At.T @ At + lam * np.eye(At.shape[1]), At.T @ B[tr])
        pr = np.c_[A[te], np.ones(len(te))] @ W; out.append(1 - ((pr - B[te]) ** 2).sum() / ((B[te] - B[te].mean(0)) ** 2).sum())
    return float(np.mean(out))
def bound(pa, pb, tau=0.01): return float(pb[pa > tau].sum())
K = int(sys.argv[1]) if len(sys.argv) > 1 else 12
runs = {}
for f in sorted(glob.glob('model_*.pt')):
    E, Z, acc = reps(load(f)); X = pca(Z, K) * 100; p = spec(X); ks = keyset(p)
    runs[f[6:-3]] = dict(X=X, p=p, ks=ks, acc=acc)
    print(f"{f[6:-3]:>45s} acc {acc:.3f} | answer freqs (90% power) {ks} orders {[order(x) for x in ks]}")
for a, b in itertools.combinations(runs, 2):
    A, B = runs[a], runs[b]
    cls = {tuple(sorted({canon(u * f) for f in A['ks']})) for u in units}
    same_class = B['ks'] in cls
    best = max(((bound(A['p'], spec(relabel(B['X'], u))), u) for u in units))
    Bu = relabel(B['X'], best[1])
    print(f"{a.split('_')[0]}:{a.split('_')[1][:5]} vs {b.split('_')[0]}:{b.split('_')[1][:5]}  same class {same_class} | ceiling {bound(A['p'], B['p']):.2f} -> {best[0]:.2f} after u={best[1]} | measured R2 {heldout_r2(A['X'], B['X']):.2f} -> {heldout_r2(A['X'], Bu):.2f} | one-rotation retrieval {key(A['X'] / 100, B['X'] / 100):.3f} -> {key(A['X'] / 100, Bu / 100):.3f}")
