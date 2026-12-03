# Size test without the small-model bias.
# The leave-one-out test scores each model against a consensus of the OTHER nine, and seven of those are under 1.2B,
# so a big model is graded against small models. Here every pair is scored on its own:
#   1. mutual nearest neighbours (Huh et al. 2024, k=10) on the test sentences, raw standardized features
#   2. held-out Procrustes R² after PCA to 128 dims, averaged both directions
# Then: do the three big models (1.4B-1.7B) agree more with each other than small models do?
import glob, itertools, numpy as np
from scipy.linalg import orthogonal_procrustes as OP
from scipy.stats import spearmanr
SIZE={"gpt2":124,"pythia-160m":160,"SmolLM2-360M":362,"gpt2-medium":355,"pythia-410m":405,"Qwen2.5-0.5B":494,
      "TinyLlama-1.1B-intermediate-step-1431k-3T":1100,"pythia-1.4b":1400,"Qwen2.5-1.5B":1540,"SmolLM2-1.7B":1710}
SHORT={"TinyLlama-1.1B-intermediate-step-1431k-3T":"TinyLlama-1.1B"}
names=sorted(SIZE,key=SIZE.get); raw={n:np.load(f"H_{n}.npy") for n in names}
N=raw[names[0]].shape[0]; perm=np.random.RandomState(0).permutation(N); tr,te=perm[:2000],perm[2000:]
def std(H): mu=H[tr].mean(0); sd=H[tr].std(0)+1e-6; return (H-mu)/sd
def pca(Z,k=128):
    Vt=np.linalg.svd(Z[tr],full_matrices=False)[2]; Y=Z@Vt[:k].T; return Y/np.sqrt((Y[tr]**2).sum(1).mean())
def knn(X,k=10):
    U=X/np.linalg.norm(X,axis=1,keepdims=True); G=U@U.T; np.fill_diagonal(G,-9); return np.argsort(-G,1)[:,:k]
def mknn(a,b,k=10): return float(np.mean([len(set(x)&set(y))/k for x,y in zip(a,b)]))
def pr2(A,B):
    R=OP(A[tr],B[tr])[0]; P=A[te]@R; return float(1-((P-B[te])**2).sum()/((B[te]-B[te].mean(0))**2).sum())
Z={n:std(raw[n]) for n in names}; Y={n:pca(Z[n]) for n in names}; K={n:knn(Z[n][te]) for n in names}
M=np.zeros((len(names),)*2); R=np.zeros_like(M)
for i,j in itertools.combinations(range(len(names)),2):
    a,b=names[i],names[j]; M[i,j]=M[j,i]=mknn(K[a],K[b]); R[i,j]=R[j,i]=0.5*(pr2(Y[a],Y[b])+pr2(Y[b],Y[a]))
big={"pythia-1.4b","Qwen2.5-1.5B","SmolLM2-1.7B"}; tiny={"gpt2","pythia-160m"}
fam={"gpt2":"gpt2","gpt2-medium":"gpt2","pythia-160m":"pythia","pythia-410m":"pythia","pythia-1.4b":"pythia",
     "Qwen2.5-0.5B":"qwen","Qwen2.5-1.5B":"qwen","SmolLM2-360M":"smol","SmolLM2-1.7B":"smol","TinyLlama-1.1B-intermediate-step-1431k-3T":"llama"}
for title,X in (("mutual 10-nearest-neighbour overlap (Huh et al.; chance 0.01)",M),("held-out Procrustes R² (128 dims)",R)):
    print(f"\n== {title}")
    print(" "*16+"".join(f"{SHORT.get(n,n)[:9]:>10s}" for n in names))
    for i,n in enumerate(names): print(f"{SHORT.get(n,n)[:15]:>15s} "+"".join("     -    " if i==j else f"{X[i,j]:10.3f}" for j in range(len(names))))
    groups={"big ~ big":[],"big ~ smaller":[],"smaller ~ smaller":[],"same family":[],"cross family":[]}
    for i,j in itertools.combinations(range(len(names)),2):
        a,b=names[i],names[j]; nb=(a in big)+(b in big)
        groups["big ~ big" if nb==2 else "big ~ smaller" if nb==1 else "smaller ~ smaller"].append(X[i,j])
        groups["same family" if fam[a]==fam[b] else "cross family"].append(X[i,j])
    for g,v in groups.items(): print(f"  {g:>18s}: mean {np.mean(v):.3f}  (n={len(v)} pairs)")
    # cross-family only, so a family tie does not do the work
    cf=[(SIZE[names[i]],SIZE[names[j]],X[i,j]) for i,j in itertools.combinations(range(len(names)),2) if fam[names[i]]!=fam[names[j]]]
    s=[np.log(a)+np.log(b) for a,b,_ in cf]; mn=[np.log(min(a,b)) for a,b,_ in cf]; v=[x for *_,x in cf]
    print(f"  cross-family pairs (n={len(cf)}): Spearman with log size of the pair {spearmanr(s,v)[0]:+.2f}, with the smaller model's size {spearmanr(mn,v)[0]:+.2f}")
    print("  mean agreement with all other models:")
    for i,n in enumerate(sorted(names,key=SIZE.get)):
        k=names.index(n); print(f"    {SHORT.get(n,n):>15s} {SIZE[n]:>5d}M  {np.mean([X[k,j] for j in range(len(names)) if j!=k]):.3f}")
np.savez("pairs.npz",names=np.array(names),mknn=M,r2=R)

# Within each family: as the model grows, does it move toward the big models of OTHER families and away from the small ones?
# Reference sets exclude the model's own family, so a family tie cannot do the work.
ladders=[("gpt2",["gpt2","gpt2-medium"]),("pythia",["pythia-160m","pythia-410m","pythia-1.4b"]),
         ("qwen",["Qwen2.5-0.5B","Qwen2.5-1.5B"]),("smol",["SmolLM2-360M","SmolLM2-1.7B"])]
for title,X in (("mutual-kNN",M),("Procrustes R²",R)):
    print(f"\n== family ladders ({title}): agreement with other-family models >=1.1B vs <=0.5B, and the difference")
    for f,ms in ladders:
        row=[]
        for m in ms:
            i=names.index(m); bigs=[j for j,n in enumerate(names) if fam[n]!=f and SIZE[n]>=1100]; sm=[j for j,n in enumerate(names) if fam[n]!=f and SIZE[n]<=500]
            b=np.mean([X[i,j] for j in bigs]); s=np.mean([X[i,j] for j in sm]); row.append(f"{SHORT.get(m,m)} big {b:.3f} small {s:.3f} diff {b-s:+.3f}")
        print(f"  {f:>7s}: "+"  ->  ".join(row))
