# A Schur bound on Plato's Key for group-indexed representations.
# Rows of A and B are indexed by group elements. Any linear map B ~ A W acts on each Fourier component separately
# (B^(f) = A^(f) W), so B's power at a frequency where A has none cannot be reproduced. Bound: R2(A->B) <= share of B's
# power on frequencies where A has power. We test the bound against the measured held-out R2 of a linear map.
import itertools, numpy as np
P = 97; rng = np.random.RandomState(0)
def spec(X):
    F = np.fft.rfft(X - X.mean(0), axis=0); pw = (np.abs(F) ** 2).sum(1); pw[0] = 0; return pw / pw.sum()
def pca(X, k):
    X = X - X.mean(0); U, s, Vt = np.linalg.svd(X, full_matrices=False); return X @ Vt[:k].T
def heldout_r2(A, B, splits=40, lam=1e-3):
    out = []
    for _ in range(splits):
        p = rng.permutation(P); tr, te = p[:64], p[64:]
        At = np.c_[A[tr], np.ones(len(tr))]; W = np.linalg.solve(At.T @ At + lam * np.eye(At.shape[1]), At.T @ B[tr])
        pr = np.c_[A[te], np.ones(len(te))] @ W; out.append(1 - ((pr - B[te]) ** 2).sum() / ((B[te] - B[te].mean(0)) ** 2).sum())
    return float(np.mean(out))
def bound(pa, pb, tau=0.01): return float(pb[pa > tau].sum())
E = {s: np.load(f"add_E_{s}.npy") for s in (1, 2, 3)}
K = 12; X = {s: pca(E[s], K) for s in E}; S = {s: spec(X[s]) for s in E}
print("Addition networks (Z/97), PCA to 12 dims. Bound = share of B's power on frequencies where A has >= 1% of its power.")
rows = []
for a, b in itertools.permutations(E, 2):
    r2 = heldout_r2(X[a], X[b]); bd = bound(S[a], S[b]); rows.append((bd, r2))
    print(f"  seed {a} -> seed {b}: Schur bound {bd:.3f} | measured held-out R2 {r2:.3f}")
for s in E:
    print(f"  seed {s} -> itself (control): bound {bound(S[s], S[s]):.3f} | measured {heldout_r2(X[s], X[s]):.3f}")
# relabel B by the automorphism that best aligns frequency supports, and recompute both
print("After relabelling B by n -> a*n (the a maximising the bound):")
for a, b in itertools.permutations(E, 2):
    best = max(((bound(S[a], spec(X[b][[(u * n) % P for n in range(P)]])), u) for u in range(1, P)))
    Xb = X[b][[(best[1] * n) % P for n in range(P)]]
    print(f"  seed {a} -> seed {b}, a = {best[1]:>2d}: bound {best[0]:.3f} | measured {heldout_r2(X[a], Xb):.3f}")
