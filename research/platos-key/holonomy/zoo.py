# The model zoo as a sheaf: is there one shared space behind every pairwise Plato's Key rotation?
# 1. Pairwise Procrustes maps R_ij (X_i R_ij ~ X_j) in each model's top-k PCA basis.
# 2. Synchronisation / generalised Procrustes: one rotation Q_i per model into a shared space S.
#    Frustration of edge ij = ||R_ij - Q_i Q_j^T|| / sqrt(2k): 0 if one shared space explains everything.
#    Connection Laplacian L = D - [R_ij]: its k smallest eigenvalues are 0 exactly when the zoo is flat.
# 3. Leave-one-model-out: build S from the others, align the held-out model to S, then ask whether each
#    held-out sentence lands nearest its own point in S (top-1 retrieval among 1000), vs pairwise.
# 4. Spacing ratios of the loop's twist angles vs random-matrix values (Poisson 0.386, COE 0.536, CUE 0.603).
import glob, json, itertools, sys, numpy as np
from scipy.linalg import orthogonal_procrustes as OP
files=sorted(glob.glob("H_*.npy")); names=[f[2:-4] for f in files]; raw={n:np.load(f) for n,f in zip(names,files)}
N=len(next(iter(raw.values()))); perm=np.random.RandomState(0).permutation(N); tr,te=perm[:2000],perm[2000:]
rng=np.random.RandomState(2); out={"models":names}
def prep(H,k,white=False):
    mu=H[tr].mean(0); sd=H[tr].std(0)+1e-6; Z=(H-mu)/sd; U,S,Vt=np.linalg.svd(Z[tr],full_matrices=False); Z=Z@Vt[:k].T
    if white: Z=Z/ (S[:k]/np.sqrt(len(tr)))
    return Z/np.sqrt((Z[tr]**2).sum(1).mean())
def dist(H): return np.linalg.norm(H-np.eye(len(H)))/np.sqrt(2*len(H))
def gpa(Xs,idx,it=30):
    S=Xs[0][idx].copy()
    for _ in range(it):
        Qs=[OP(X[idx],S)[0] for X in Xs]; S=np.mean([X[idx]@Q for X,Q in zip(Xs,Qs)],0)
    return S,Qs
def top1(P,T):  # P: mapped held-out sentences, T: targets, both on the test set; cosine nearest neighbour
    P=P/np.linalg.norm(P,axis=1,keepdims=True); T=T/np.linalg.norm(T,axis=1,keepdims=True); return float(np.mean(np.argmax(P@T.T,1)==np.arange(len(P))))
def rstat(H):
    ph=np.sort(np.angle(np.linalg.eigvals(H)));ph=ph[ph>1e-9]; s=np.diff(ph); s=s[s>1e-9]
    r=np.minimum(s[1:],s[:-1])/np.maximum(s[1:],s[:-1]); return float(np.mean(r)) if len(r) else float('nan')
for white in (False,True):
  for k in (32,64,128):
    Z={n:prep(raw[n],k,white) for n in names}; n=len(names); tag=f"{'whitened' if white else 'raw'} k={k}"
    Rm={(a,b):OP(Z[a][tr],Z[b][tr])[0] for a in names for b in names if a!=b}
    # matched noise floor for a single edge: two independent bootstrap fits of the same map
    fl=[]
    for a,b in list(itertools.combinations(names,2))[:6]:
        s1,s2=rng.choice(tr,len(tr)),rng.choice(tr,len(tr)); fl.append(np.linalg.norm(OP(Z[a][s1],Z[b][s1])[0]-OP(Z[a][s2],Z[b][s2])[0])/np.sqrt(2*k))
    S,Qs=gpa([Z[m] for m in names],tr); Q=dict(zip(names,Qs))
    fr={f"{a}~{b}":float(np.linalg.norm(Rm[(a,b)]-Q[a]@Q[b].T)/np.sqrt(2*k)) for a,b in itertools.combinations(names,2)}
    # connection Laplacian, normalised by degree
    L=np.zeros((n*k,n*k))
    for i,a in enumerate(names):
        L[i*k:(i+1)*k,i*k:(i+1)*k]=(n-1)*np.eye(k)
        for j,b in enumerate(names):
            if i!=j: L[i*k:(i+1)*k,j*k:(j+1)*k]=-Rm[(a,b)]
    ev=np.linalg.eigvalsh((L+L.T)/2)/(n-1)
    hol=[dist(Rm[(a,b)]@Rm[(b,c)]@Rm[(c,a)]) for a,b,c in itertools.combinations(names,3)]
    rs=[rstat(Rm[(a,b)]@Rm[(b,c)]@Rm[(c,a)]) for a,b,c in itertools.combinations(names,3)]
    # leave one model out
    loo={}
    for h in names:
        others=[m for m in names if m!=h]; Sx,Qx=gpa([Z[m] for m in others],tr)
        Sfull=np.mean([Z[m]@q for m,q in zip(others,Qx)],0)          # shared coordinates for every sentence
        Rh=OP(Z[h][tr],Sfull[tr])[0]; shared=top1(Z[h][te]@Rh,Sfull[te])
        pair=np.mean([top1(Z[h][te]@Rm[(h,m)],Z[m][te]) for m in others])
        # does S get better with more models? build it from 1, 2, ... of the others
        grow=[]
        for r in range(1,len(others)+1):
            sub=others[:r]; Sg,Qg=gpa([Z[m] for m in sub],tr); Sgf=np.mean([Z[m]@q for m,q in zip(sub,Qg)],0)
            grow.append(top1(Z[h][te]@OP(Z[h][tr],Sgf[tr])[0],Sgf[te]))
        loo[h]=dict(shared_top1=shared,pairwise_top1=float(pair),growth=grow)
    out[tag]=dict(edge_noise_floor=float(np.mean(fl)),frustration=fr,laplacian_lowest=[float(x) for x in ev[:k+3]],
                  holonomy_mean=float(np.mean(hol)),holonomy_all=hol,twist_spacing_r=float(np.nanmean(rs)),leave_one_out=loo)
    print(f"\n== {tag}: {n} models, {len(hol)} triangles")
    print(f"edge noise floor {np.mean(fl):.3f} | frustration mean {np.mean(list(fr.values())):.3f} (min {min(fr.values()):.3f}, max {max(fr.values()):.3f}) | holonomy mean {np.mean(hol):.3f}")
    print(f"connection Laplacian: lowest k eigenvalues mean {ev[:k].mean():.4f} (max {ev[k-1]:.4f}), next {ev[k]:.4f}  [flat zoo: first k = 0]")
    print(f"twist-angle spacing ratio <r> = {np.nanmean(rs):.3f}  (Poisson 0.386, COE 0.536, CUE 0.603)")
    for h,v in loo.items(): print(f"  held out {h:>16s}: top-1 into shared space {v['shared_top1']:.3f} vs pairwise mean {v['pairwise_top1']:.3f} | growth with models in S: "+" ".join(f"{g:.3f}" for g in v['growth']))
    sys.stdout.flush()
json.dump(out,open("zoo.json","w"),indent=1,default=float)
