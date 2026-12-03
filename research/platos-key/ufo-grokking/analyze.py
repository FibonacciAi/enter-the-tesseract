# Do UFO-trained grokkers land in the same representation across seeds?
# Predictions written before any result (see README.md): plain-trained seeds are not one rotation apart; a UFO cannot
# fix WHICH frequencies a seed uses, because its loss is unchanged when the residues are relabelled by an automorphism
# of the multiplicative group (n -> n^u). So UFO seeds should still differ, and the difference should be an automorphism:
# one rotation fails, rotation x automorphism succeeds.
import sys, glob, json, itertools, re, numpy as np, torch
from scipy.linalg import orthogonal_procrustes as OP
sys.path.insert(0, "are-ufos-real")
from ufo.model import ArithmeticTransformer
from ufo.data import TOKEN_TO_ID, division_equations, encode_equation
torch.set_num_threads(1); P = 97; rng = np.random.RandomState(7)

# discrete log: n = g^k, k in Z/96
def prim_root(p):
    for g in range(2, p):
        if all(pow(g, (p-1)//q, p) != 1 for q in (2, 3)): return g   # 96 = 2^5 * 3
g = prim_root(P); log = {pow(g, k, P): k for k in range(P-1)}; byk = [pow(g, k, P) for k in range(P-1)]
units = [u for u in range(1, 96) if np.gcd(u, 96) == 1]           # Aut(Z/96): 32 relabellings n -> n^u

def load(path):
    m = ArithmeticTransformer(); m.load_state_dict(torch.load(path, map_location="cpu")); m.eval(); return m

@torch.no_grad()
def reps(m):
    num = torch.tensor([TOKEN_TO_ID[str(n)] for n in range(P)])
    E = m.embedding(num).numpy()                                     # 97 x 128, one row per residue
    eqs = division_equations(); seq = torch.stack([encode_equation(e) for e in eqs])[:, :-1]
    h = m.embedding(seq) + m.position_encoding[:seq.shape[1]]; mask = m.self_attn_mask[:seq.shape[1], :seq.shape[1]]
    for b in m.blocks: h, _ = b(h, mask, None)
    Hq = h[:, 4].numpy()                                             # final residual at "=", per equation
    z = np.array([int(e.split()[-1]) for e in eqs])
    Z = np.stack([Hq[z == q].mean(0) for q in range(P)])             # mean over equations with answer q: 97 x 128
    acc = (m.output(h)[:, 4].argmax(-1).numpy() == np.array([TOKEN_TO_ID[str(q)] for q in z])).mean()
    return E, Z, float(acc)

def pca(X, k):
    X = X - X.mean(0); U, s, Vt = np.linalg.svd(X, full_matrices=False); Y = X @ Vt[:k].T; return Y / np.linalg.norm(Y)

def freqs(X, top=6):
    """power of each multiplicative frequency f in 1..48 (f and 96-f merged), residues ordered by discrete log"""
    Y = X[byk] - X[byk].mean(0); F = np.fft.rfft(Y, axis=0); pw = (np.abs(F) ** 2).sum(1); pw[0] = 0; pw = pw / pw.sum()
    keys = list(np.argsort(pw)[::-1][:top]); return keys, pw

def retrieval(A, B, pairs_tr, pairs_te):
    R = OP(A[pairs_tr[:, 0]], B[pairs_tr[:, 1]])[0]; Pq = A[pairs_te[:, 0]] @ R; Bt = B[pairs_te[:, 1]]
    d = ((Pq[:, None] - Bt[None]) ** 2).sum(2); return float((d.argmin(1) == np.arange(len(Pq))).mean())

def key(A, B, relabel=None, splits=20):
    """one rotation: fit on half the residues 1..96, retrieve the other half. relabel: residue n of A pairs with relabel[n] of B"""
    res = np.arange(1, P); out = []
    for _ in range(splits):
        pr = rng.permutation(res); tr, te = pr[:48], pr[48:]
        f = (lambda n: n) if relabel is None else (lambda n: relabel[n])
        out.append(retrieval(A, B, np.array([(n, f(n)) for n in tr]), np.array([(n, f(n)) for n in te])))
    return float(np.mean(out))

def aut_map(u): return {n: pow(n, u, P) for n in range(1, P)}

def best_aut(A, B):
    sc = [(key(A, B, aut_map(u), splits=6), u) for u in units]; return max(sc)

def null_best(A, B, n=32):
    """same selection (best of 32 relabellings) with random permutations instead of automorphisms"""
    sc = []
    for _ in range(n):
        p = rng.permutation(np.arange(1, P)); sc.append(key(A, B, {i + 1: int(p[i]) for i in range(96)}, splits=6))
    return max(sc)

def holonomy(As, k):
    """triangle loops of one-rotation maps (fit on all 96 residues): d(H) and det(H)"""
    out = []
    for a, b, c in itertools.combinations(range(len(As)), 3):
        R = lambda X, Y: OP(X[1:], Y[1:])[0]; H = R(As[a], As[b]) @ R(As[b], As[c]) @ R(As[c], As[a])
        out.append((float(np.linalg.norm(H - np.eye(k)) / np.sqrt(2 * k)), int(np.sign(np.linalg.det(H)))))
    return out

if __name__ == "__main__":
    K = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    files = sorted(glob.glob("model_*.pt")); runs = {}
    for f in files:
        name = f[6:-3]; meta = json.load(open(f"run_{name}.json"))
        E, Z, acc = reps(load(f)); runs[name] = dict(E=E, Z=Z, acc=acc, grok=meta["grok"])
    arm = lambda n: "plain" if "baseline" in n else ("UFO-attn-pattern" if "intracomponent" in n else "UFO-per-example")
    print(f"discrete log base g = {g}; {len(units)} automorphisms; PCA k = {K}\n")
    for n, r in runs.items():
        kE, pE = freqs(r["E"]); kZ, pZ = freqs(r["Z"], top=4)
        r["kE"] = kE; r["pE"] = pE; r["kZ"] = kZ; r["pZ"] = pZ
        # the embeddings come out flat (a lookup table); the group structure lives in the answer representation Z
        srt = np.sort(pZ)[::-1]; neff = int(np.searchsorted(np.cumsum(srt), 0.9) + 1)   # frequencies needed for 90% of Z's power
        part = float(1 / (pZ ** 2).sum()); partE = float(1 / (pE ** 2).sum())
        r["neff"] = neff; r["part"] = part; r["orders"] = [96 // int(np.gcd(int(f), 96)) for f in kZ]
        print(f"{n:>45s}  grok {str(r['grok']):>6s}  acc {r['acc']:.3f} | answer-rep key freqs {sorted(int(f) for f in kZ)} (orders {r['orders']}, shares {[round(float(pZ[f]), 2) for f in kZ]}) | 90% of power in {neff} freqs, participation {part:.1f} | embedding participation {partE:.1f} of 48")
    out = {"k": K, "pairs": []}
    names = list(runs)
    for a, b in itertools.combinations(names, 2):
        same_arm = arm(a) == arm(b); same_seed = a.split("_")[0] == b.split("_")[0]
        if not same_arm and not same_seed: continue
        for rep in ("E", "Z"):
            A = pca(runs[a][rep], K); B = pca(runs[b][rep], K)
            one = key(A, B); ba, u = best_aut(A, B); nul = null_best(A, B)
            sh = key(A, B, {n: int(m) for n, m in zip(range(1, P), rng.permutation(np.arange(1, P)))})
            fa = {min(int(f), 96 - int(f)) for f in runs[a]["kZ"]}; fb = {min(int(f), 96 - int(f)) for f in runs[b]["kZ"]}
            fbest = max(len({min((u * f) % 96, 96 - (u * f) % 96) for f in fa} & fb) for u in units)
            row = dict(a=a, b=b, rep=rep, same_arm=same_arm, same_seed=same_seed, one_rotation=one, rotation_x_aut=ba, best_u=u, null_best_of_32=nul, shuffled=sh, shared_freqs=len(fa & fb), shared_freqs_after_best_aut=fbest)
            out["pairs"].append(row)
            print(f"{'same arm ' + arm(a) if same_arm else 'same seed, ' + arm(a) + ' vs ' + arm(b):>42s} {a.split('_')[0]}-{b.split('_')[0]} {rep}: one rotation {one:.3f} | rotation x automorphism {ba:.3f} (u={u}; null best-of-32 {nul:.3f}) | shuffled {sh:.3f} | shared key freqs {len(fa & fb)} -> {fbest} after relabel")
    # discrete loop: the best relabelling for each pair of same-arm seeds, multiplied around every triangle (mod 96).
    # Consistent frequency choices give a product of +1 or -1 (identity up to inversion); anything else is a discrete twist.
    best_u = {(r["a"], r["b"]): r["best_u"] for r in out["pairs"] if r["rep"] == "Z" and r["same_arm"]}
    for ar in sorted({arm(n) for n in names}):
        mem = [n for n in names if arm(n) == ar]
        for a, b, c in itertools.combinations(mem, 3):
            if (a, b) in best_u and (b, c) in best_u and (a, c) in best_u:
                prod = best_u[(a, b)] * best_u[(b, c)] * pow(best_u[(a, c)], -1, 96) % 96
                print(f"discrete loop {ar} {a.split('_')[0]}-{b.split('_')[0]}-{c.split('_')[0]}: u_ab*u_bc/u_ac = {prod} mod 96" + (" (closes)" if prod in (1, 95) else " (twist)"))
    print("\nchance retrieval 1/48 = 0.021")
    for ar in sorted({arm(n) for n in names}):
        mem = [n for n in names if arm(n) == ar]
        if len(mem) >= 3:
            for rep in ("E", "Z"):
                hol = holonomy([pca(runs[n][rep], K) for n in mem], K)
                print(f"{ar} {rep}: {len(mem)} seeds, triangle holonomy d(H) {[round(h, 3) for h, _ in hol]}, det {[d for _, d in hol]}")
    json.dump(out, open(f"analysis_k{K}.json", "w"), indent=1)
