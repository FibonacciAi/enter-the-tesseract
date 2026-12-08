# Orientation (Z2) holonomy: does a loop of Procrustes maps come back mirror-flipped (det H = -1)?
# Each pair's best map is in O(k); its sign det(R_AB) depends on each model's basis, but the product of signs
# around a loop does not. A loop with product -1 cannot be fixed by any choice of one orientation per model.
import itertools, numpy as np
from scipy.linalg import orthogonal_procrustes as OP
names=['Qwen2.5-0.5B','SmolLM2-360M','TinyLlama-1.1B-intermediate-step-1431k-3T','gpt2-medium','gpt2','pythia-160m','pythia-410m']
raw={n:np.load(f'H_{n}.npy') for n in names}
N=len(raw[names[0]]);perm=np.random.RandomState(0).permutation(N);tr,te=perm[:2000],perm[2000:]
def prep(H,k):
    mu=H[tr].mean(0);sd=H[tr].std(0)+1e-6;Z=(H-mu)/sd;V=np.linalg.svd(Z[tr],full_matrices=False)[2][:k].T;Z=Z@V;return Z/np.sqrt((Z[tr]**2).sum(1).mean())
for k in (8,16,32,64,128):
    Z={n:prep(raw[n],k) for n in names}
    sg={(x,y):np.sign(np.linalg.det(OP(Z[x][tr],Z[y][tr])[0])) for x,y in itertools.combinations(names,2)}
    flipped=[t for t in itertools.combinations(names,3) if sg[(t[0],t[1])]*sg[(t[1],t[2])]*sg[(t[0],t[2])]<0]
    best=None
    for o in itertools.product([1,-1],repeat=len(names)):
        o=dict(zip(names,o));bad=[e for e,v in sg.items() if v!=o[e[0]]*o[e[1]]]
        if best is None or len(bad)<len(best):best=bad
    print(f"k={k:>3}: mirror-flipped triangles {len(flipped)}/35 | fewest edges breaking one orientation per model: {len(best)}"+(f"  {[(a[:12],b[:12]) for a,b in best]}" if len(best)<=3 else ""))
k=8;Z={n:prep(raw[n],k) for n in names};a,b='SmolLM2-360M','gpt2-medium'
M=Z[a][tr].T@Z[b][tr];U,s,Vt=np.linalg.svd(M);Ro=U@Vt;D=np.eye(k);D[-1,-1]=-1;Rs=U@D@Vt
err=lambda R:((Z[a][te]@R-Z[b][te])**2).sum()/((Z[b][te])**2).sum()
rng=np.random.RandomState(0);fl=np.mean([np.linalg.det(np.linalg.svd(Z[a][i].T@Z[b][i])[0]@np.linalg.svd(Z[a][i].T@Z[b][i])[2])<0 for i in (rng.choice(tr,len(tr)) for _ in range(200))])
print(f"\nk=8 edge {a} ~ {b}: best map det {round(np.linalg.det(Ro)):+d}; reflection in {fl:.0%} of 200 bootstrap resamples")
print(f"  held-out error: best (mirror) {err(Ro):.3f} vs forced proper rotation {err(Rs):.3f}")
print(f"  shared singular values (relative): {np.round(s/s[0],3)}  -> the flip sits in the weakest shared direction")
