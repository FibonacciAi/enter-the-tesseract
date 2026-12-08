import numpy as np, json, itertools
from scipy.linalg import orthogonal_procrustes
rng=np.random.RandomState(7)
def norm(A): A=A-A.mean(0); return A/np.linalg.norm(A)
def key(A,B,tr,te):
    """fit one rotation + scale on rows tr, report held-out nearest-neighbour retrieval and chance"""
    A=norm(A);B=norm(B); R,_=orthogonal_procrustes(A[tr],B[tr]); s=np.trace((A[tr]@R).T@B[tr])/np.trace(A[tr].T@A[tr])
    P=s*A[te]@R; Bt=B[te]; d=((P[:,None,:]-Bt[None,:,:])**2).sum(2); return float((d.argmin(1)==np.arange(len(te))).mean()), 1/len(te)
def shuffled(A,B,tr,te):
    Bs=B.copy(); Bs[tr]=B[rng.permutation(tr)]; return key(A,Bs,tr,te)[0]
out={}
# sameness
p=97;E={s:np.load(f"add_E_{s}.npy") for s in (1,2,3)}
def freqs(M,k=6):
    F=np.fft.rfft(M-M.mean(0),axis=0); pw=(np.abs(F)**2).sum(1); pw[0]=0; return set(np.argsort(pw)[::-1][:k].tolist()),pw/pw.sum()
def fourier_coords(M,ks):
    """Schur: coordinates of each residue on the chosen frequencies (cos, sin) - the irreps, a canonical basis"""
    n=np.arange(p); return np.concatenate([np.stack([np.cos(2*np.pi*k*n/p),np.sin(2*np.pi*k*n/p)],1) for k in sorted(ks)],1)
for a,b in itertools.combinations((1,2,3),2):
    acc=[];sh=[]
    for r in range(20):
        perm=rng.permutation(p); tr,te=perm[:48],perm[48:]
        acc.append(key(E[a],E[b],tr,te)[0]); sh.append(shuffled(E[a],E[b],tr,te))
    fa,_=freqs(E[a]);fb,_=freqs(E[b])
    out[f"add {a}-{b}"]={'heldout_retrieval':float(np.mean(acc)),'shuffled_control':float(np.mean(sh)),'chance':1/49,'freqs_a':sorted(fa),'freqs_b':sorted(fb),'shared':sorted(fa&fb)}
    print(f"add seeds {a}-{b}: one rotation -> held-out retrieval {np.mean(acc):.3f} (shuffled {np.mean(sh):.3f}, chance {1/49:.3f}); freqs {sorted(fa)} vs {sorted(fb)}")
# difference + control
for m in ("mu","mod3"):
    A=np.load(f"{m}_H_1.npy");B=np.load(f"{m}_H_2.npy"); acc=[];sh=[]
    for r in range(10):
        perm=rng.permutation(len(A)); tr,te=perm[:1500],perm[1500:1550]
        acc.append(key(A,B,tr,te)[0]); sh.append(shuffled(A,B,tr,te))
    out[m]={'heldout_retrieval':float(np.mean(acc)),'shuffled_control':float(np.mean(sh)),'chance':1/50}
    print(f"{m:5s} seeds 1-2: one rotation -> held-out retrieval among 50 numbers {np.mean(acc):.3f} (shuffled {np.mean(sh):.3f}, chance 0.020)")
json.dump(out,open('plato.json','w'),indent=1)
