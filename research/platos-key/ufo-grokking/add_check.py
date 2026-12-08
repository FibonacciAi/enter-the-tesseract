# Same test on our earlier grokked addition networks (MLP, (a+b) mod 97, three seeds, research/platos-key/grokking).
# Group Z/97 under addition; its automorphisms are n -> a*n (96 of them). Calibrated against best-of-96 random relabellings.
import itertools, numpy as np
from scipy.linalg import orthogonal_procrustes as OP
P=97; rng=np.random.RandomState(7); K=12
E={s:np.load(f"add_E_{s}.npy") for s in (1,2,3)}
def pca(X,k):
    X=X-X.mean(0); U,s,Vt=np.linalg.svd(X,full_matrices=False); Y=X@Vt[:k].T; return Y/np.linalg.norm(Y)
def ret(A,B,f,splits):
    out=[]
    for _ in range(splits):
        pr=rng.permutation(P); tr,te=pr[:48],pr[48:]
        R=OP(A[tr],B[[f[n] for n in tr]])[0]; Pq=A[te]@R; Bt=B[[f[n] for n in te]]
        d=((Pq[:,None]-Bt[None])**2).sum(2); out.append((d.argmin(1)==np.arange(len(te))).mean())
    return float(np.mean(out))
def freqs(X,top=6):
    F=np.fft.rfft(X-X.mean(0),axis=0); pw=(np.abs(F)**2).sum(1); pw[0]=0; return set(np.argsort(pw)[::-1][:top].tolist())
ident={n:n for n in range(P)}; best={}
for a,b in itertools.combinations((1,2,3),2):
    A,B=pca(E[a],K),pca(E[b],K)
    one=ret(A,B,ident,20)
    sc=sorted(((ret(A,B,{n:(u*n)%P for n in range(P)},6),u) for u in range(1,P)),reverse=True); ba,u=sc[0]
    nul=max(ret(A,B,dict(enumerate(rng.permutation(P))),6) for _ in range(96))
    conf=ret(A,B,{n:(u*n)%P for n in range(P)},20)
    fa,fb=freqs(E[a]),freqs(E[b]); fu={min((u*f)%P,P-(u*f)%P) for f in fa}
    best[(a,b)]=u
    print(f"addition seeds {a}-{b}: one rotation {one:.3f} | rotation x automorphism {ba:.3f} at a={u} (re-scored on 20 fresh splits: {conf:.3f}) | null best-of-96 {nul:.3f} | key freqs {sorted(fa)} vs {sorted(fb)}; seed {a}'s set times {u} -> {sorted(fu)}")
p=best[(1,2)]*best[(2,3)]*pow(best[(1,3)],-1,P)%P
print(f"discrete loop 1-2-3: a12*a23/a13 = {p} mod 97" + (" (closes)" if p in (1,96) else " (twist)"))
print("chance 1/49 = 0.020")
