# Control for the spin-glass result: can models that share ONE geometry exactly (random rotations/reflections of the
# same states, so a consistent handedness exists by construction) still show stable frustration through our pipeline?
#   C1: X_i = X0 Q_i + sigma*noise                (same variance ordering; frustration should be noise only)
#   C2: X_i = (Y0 * d_i) Q_i + sigma*noise        (Y0 = X0 in its PC basis; d_i = exp(tau*N(0,1)) reweights directions,
#                                                  so each fake model's top-k subspace differs)
# Same pipeline as spin.py: standardize, top-k PCs on 2,000 chunks, Procrustes bond signs, 100 bootstraps.
import sys, itertools, numpy as np
from scipy.linalg import orthogonal_procrustes as OP
TEN=['gpt2','pythia-160m','gpt2-medium','SmolLM2-360M','pythia-410m','Qwen2.5-0.5B',
     'TinyLlama-1.1B-intermediate-step-1431k-3T','pythia-1.4b','Qwen2.5-1.5B','SmolLM2-1.7B']
N0=3000; perm=np.random.RandomState(0).permutation(N0); tr,te=perm[:2000],perm[2000:]
KS=(4,6,8,12,16,24,32,64)
def base64(H):
    mu=H[tr].mean(0); sd=H[tr].std(0)+1e-6; Z=(H-mu)/sd; return Z@np.linalg.svd(Z[tr],full_matrices=False)[2][:64].T
def cut(B,k): Z=B[:,:k]; return Z/np.sqrt((Z[tr]**2).sum(1).mean())
def sign(A,B): U,s,Vt=np.linalg.svd(A.T@B); return int(np.sign(np.linalg.det(U@Vt)))
def r2(A,B): R=OP(A[tr],B[tr])[0]; P=A[te]@R; return 1-((P-B[te])**2).sum()/((B[te]-B[te].mean(0))**2).sum()
rng=np.random.RandomState(1); boots=[rng.choice(tr,len(tr)) for _ in range(100)]
def stats(bases,label,only=None):
    names=list(range(len(bases))); E=list(itertools.combinations(names,2)); out=[]
    for k in (only or KS):
        Z=[cut(b,k) for b in bases]; sg={e:sign(Z[e[0]][tr],Z[e[1]][tr]) for e in E}
        pf={e:np.mean([sign(Z[e[0]][i],Z[e[1]][i])!=sg[e] for i in boots]) for e in E}
        tri=list(itertools.combinations(names,3)); fr=lambda t: sg[(t[0],t[1])]*sg[(t[1],t[2])]*sg[(t[0],t[2])]<0
        conf={e for e in E if pf[e]<=0.05}; ct=[t for t in tri if all(e in conf for e in itertools.combinations(t,2))]
        R2=np.mean([0.5*(r2(Z[a],Z[b])+r2(Z[b],Z[a])) for a,b in E])
        out.append(f"k={k:>2}: R² {R2:.3f} | frustrated {sum(map(fr,tri)):>3}/{len(tri)} | stable bonds {len(conf):>2}/{len(E)} | frustrated among all-stable triangles {sum(map(fr,ct)):>3}/{len(ct)}")
    print(f"== {label}"); print("\n".join(out), flush=True)
X0=np.load('H_gpt2-medium.npy').astype(np.float64); mu=X0[tr].mean(0); sd=X0[tr].std(0)+1e-6; X0=(X0-mu)/sd
D=X0.shape[1]; V=np.linalg.svd(X0[tr],full_matrices=False)[2].T; Y0=X0@V
def rot(seed):
    Q,_=np.linalg.qr(np.random.RandomState(seed).randn(D,D))
    if np.random.RandomState(seed+999).rand()<0.5: Q[:,0]*=-1        # random handedness
    return Q
Qs=[rot(100+i) for i in range(10)]
def fake(sigma,tau,seed=0):
    r=np.random.RandomState(seed); out=[]
    for i in range(10):
        d=np.exp(tau*r.randn(D)) if tau>0 else np.ones(D)
        X=(Y0*d)@Qs[i] if tau>0 else X0@Qs[i]
        out.append(base64(X+sigma*r.randn(*X.shape)))
    return out
mode=sys.argv[1]
if mode=="calib":
    real=[base64(np.load(f'H_{n}.npy').astype(np.float64)) for n in TEN]
    stats(real,"real 10 models",only=(8,64))
    for s in (1.0,2.0,3.0):
        stats(fake(s,0),f"C1 sigma={s}",only=(8,64))
else:
    sigma=float(sys.argv[2])
    stats(fake(sigma,0),f"C1: rotations + noise, sigma={sigma}")
    for tau in ([float(t) for t in sys.argv[3].split(",")] if len(sys.argv)>3 else (0.3,0.6,1.0)):
        stats(fake(sigma,tau),f"C2: rotations + noise + reweighted directions, sigma={sigma}, tau={tau}")
