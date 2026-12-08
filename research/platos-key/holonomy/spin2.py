# Where does frustration live? Around a frustrated triangle the loop map H = R_ab R_bc R_ca (in O(k)) has det -1, so it has
# an eigenvalue at -1: one direction comes back reversed. We find that direction (in model a's PCA basis, variance-ordered)
# and measure how much of it lies in the weaker half of a's principal components. Uniform would be 0.5.
# Also the converse: unfrustrated triangles, the eigenvector of H farthest from +1, same measure (a control for "loops
# always go wrong at the bottom").
import itertools, numpy as np
from scipy.linalg import orthogonal_procrustes as OP
TEN=['gpt2','pythia-160m','gpt2-medium','SmolLM2-360M','pythia-410m','Qwen2.5-0.5B',
     'TinyLlama-1.1B-intermediate-step-1431k-3T','pythia-1.4b','Qwen2.5-1.5B','SmolLM2-1.7B']
raw={n:np.load(f'H_{n}.npy') for n in TEN}
N0=len(raw[TEN[0]]); perm=np.random.RandomState(0).permutation(N0); tr=perm[:2000]
_P={}
def _base(n):
    if n not in _P:
        H=raw[n]; mu=H[tr].mean(0); sd=H[tr].std(0)+1e-6; Z=(H-mu)/sd; _P[n]=Z@np.linalg.svd(Z[tr],full_matrices=False)[2][:64].T
    return _P[n]
def prep(n,k):   # same as before: standardize, top-k PCs on the training sentences, unit mean row norm (basis computed once)
    Z=_base(n)[:,:k]; return Z/np.sqrt((Z[tr]**2).sum(1).mean())
for k in (8,16,32,64):
    Z={n:prep(n,k) for n in TEN}; R={}
    for a,b in itertools.permutations(TEN,2): R[(a,b)]=OP(Z[a][tr],Z[b][tr])[0]
    fr=[];un=[];pos=[]
    for t in itertools.combinations(TEN,3):
        for a,b,c in (t,(t[1],t[2],t[0]),(t[2],t[0],t[1])):           # read the loop from each model's own basis
            H=R[(a,b)]@R[(b,c)]@R[(c,a)]; w,V=np.linalg.eig(H)
            if np.linalg.det(H)<0:
                i=np.argmin(np.abs(w+1)); v=np.real(V[:,i]); v/=np.linalg.norm(v); fr.append((v[k//2:]**2).sum())
                pos.append(np.sum(np.arange(k)*v**2)/(k-1))
            else:
                i=np.argmin(np.real(w)); v=V[:,i]; v=np.abs(v)**2; v/=v.sum(); un.append(v[k//2:].sum())
    print(f"k={k:>2}: frustrated loops {len(fr)//3}/120 | reversed direction's weight in the weaker half of PCs: "
          f"mean {np.mean(fr):.2f} (median {np.median(fr):.2f}; uniform 0.50), mean position {np.mean(pos):.2f} (0 = top PC, 1 = bottom) | "
          f"unfrustrated loops, worst direction: {np.mean(un):.2f}" if fr else f"k={k}: no frustrated loops")
