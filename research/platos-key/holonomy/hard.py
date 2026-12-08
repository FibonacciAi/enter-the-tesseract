# Fine-grained test: can a model's sentence be told apart from 5 code-made near-duplicates (swap, delete, replace,
# repeat a word, reverse four words) after mapping into the shared space? Chance = 1/6.
# Each model is held out; the shared space is built from the others (rotations fitted on the 2000 training sentences only).
import glob, json, numpy as np
from scipy.linalg import orthogonal_procrustes as OP
from scipy.stats import spearmanr
SIZE={"gpt2":124,"pythia-160m":160,"SmolLM2-360M":362,"gpt2-medium":355,"pythia-410m":405,"Qwen2.5-0.5B":494,"TinyLlama-1.1B-intermediate-step-1431k-3T":1100,"pythia-1.4b":1400,"Qwen2.5-1.5B":1540,"SmolLM2-1.7B":1710}
texts=open("texts.txt").read().split("\n"); N=len(texts); perm=np.random.RandomState(0).permutation(N); tr=perm[:2000]
base=np.load("variants_base.npy"); B=len(base)//5; bases=base[::5]
names=[f[2:-4] for f in sorted(glob.glob("V_*.npy")) if __import__("os").path.exists(f"H_{f[2:-4]}.npy")]
def fit(H,k):
    mu=H[tr].mean(0); sd=H[tr].std(0)+1e-6; Vt=np.linalg.svd(((H-mu)/sd)[tr],full_matrices=False)[2][:k].T
    sc=np.sqrt(((((H-mu)/sd)@Vt)[tr]**2).sum(1).mean()); return lambda X:((X-mu)/sd)@Vt/sc
def gpa(Xs,it=40):
    S=Xs[0][tr].copy()
    for _ in range(it): Qs=[OP(X[tr],S)[0] for X in Xs]; S=np.mean([X[tr]@Q for X,Q in zip(Xs,Qs)],0)
    return [OP(X[tr],S)[0] for X in Xs],S
def items(n,f):   # for each base sentence: [original, 5 variants] in model n's prepped coordinates
    Ho=f(np.load(f"H_{n}.npy")); Hv=f(np.load(f"V_{n}.npy"))
    return np.stack([np.vstack([Ho[bases[b]],Hv[5*b:5*b+5]]) for b in range(B)])   # (B,6,k)
def acc(P,T):     # P,T (B,6,k): each of the 6 must pick itself among its own group of 6 (Euclidean)
    d=((P[:,:,None,:]-T[:,None,:,:])**2).sum(-1); return float(np.mean(np.argmin(d,2)==np.arange(6)[None,:])), (np.argmin(d,2)==np.arange(6)[None,:]).mean(0)
out={}
print("models:",names)
for k in (32,64,128):
    fs={n:fit(np.load(f"H_{n}.npy"),k) for n in names}; Z={n:fs[n](np.load(f"H_{n}.npy")) for n in names}; I={n:items(n,fs[n]) for n in names}
    res={}
    for h in names:
        others=[m for m in names if m!=h]; Qs,S=gpa([Z[m] for m in others]); Rh=OP(Z[h][tr],S)[0]
        T=np.mean([I[m]@Q for m,Q in zip(others,Qs)],0); P=I[h]@Rh; a,per=acc(P,T)
        pair=np.mean([acc(I[h]@OP(Z[h][tr],Z[m][tr])[0],I[m])[0] for m in others])
        own=acc(I[h],I[h])[0]
        res[h]=dict(size=SIZE.get(h),shared=a,pairwise=pair,per_edit=per.tolist())
    print(f"\n== k={k}: pick the right sentence among itself + 5 near-duplicates (chance 0.167)")
    for h,v in res.items(): print(f"  {h:>42s} {str(v['size'])+'M':>6s} | into shared space {v['shared']:.3f} | to one partner (mean) {v['pairwise']:.3f}")
    pe=np.mean([v['per_edit'] for v in res.values()],0)
    print("  by item (mean over models): original %.2f | swap %.2f | delete %.2f | replace %.2f | repeat %.2f | reverse4 %.2f"%tuple(pe))
    sz=[(v['size'],v['shared']) for v in res.values() if v['size']]
    if len(sz)>3: print(f"  size vs accuracy: Spearman {spearmanr(*zip(*sz))[0]:+.2f} (n={len(sz)})")
    out[k]=res
json.dump(out,open("hard.json","w"),indent=1,default=float)
