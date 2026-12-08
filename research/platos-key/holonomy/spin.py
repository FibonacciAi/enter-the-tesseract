# Model alignment as a Z2 spin glass. Each model has an arbitrary handedness (a gauge); each pair's best Procrustes map
# carries a sign det(R_AB) = +-1 (a bond). Loops with product -1 are frustrated plaquettes; the fewest broken bonds over
# all gauge choices is the ground-state energy.
# Exact fact used throughout: forcing a pair's map to the other handedness costs exactly its smallest shared singular value
# s_k (training objective tr(R^T M) drops from sum s_i to sum s_i - 2 s_k). So bond strength J_AB = s_k(M_AB).
# Test 1 (weak bonds): are the bonds broken in the weighted ground state lighter than they would be if strengths were
#   unrelated to signs? Null: shuffle J across edges, signs fixed.
# Test 2 (temperature): bootstrap the sentences (PCA bases fixed, so only the data move). p_flip = share of resamples where
#   a bond's sign changes. If frustration vanishes on confident bonds, it is thermal (a hidden consistent orientation);
#   if confident bonds are still frustrated, it is quenched: a real spin glass.
import itertools, numpy as np
from scipy.stats import spearmanr
TEN=['gpt2','pythia-160m','gpt2-medium','SmolLM2-360M','pythia-410m','Qwen2.5-0.5B',
     'TinyLlama-1.1B-intermediate-step-1431k-3T','pythia-1.4b','Qwen2.5-1.5B','SmolLM2-1.7B']
SEVEN=['Qwen2.5-0.5B','SmolLM2-360M','TinyLlama-1.1B-intermediate-step-1431k-3T','gpt2-medium','gpt2','pythia-160m','pythia-410m']
raw={n:np.load(f'H_{n}.npy') for n in TEN}
N0=len(raw[TEN[0]]); perm=np.random.RandomState(0).permutation(N0); tr=perm[:2000]
_P={}
def _base(n):
    if n not in _P:
        H=raw[n]; mu=H[tr].mean(0); sd=H[tr].std(0)+1e-6; Z=(H-mu)/sd; _P[n]=Z@np.linalg.svd(Z[tr],full_matrices=False)[2][:64].T
    return _P[n]
def prep(n,k):   # same as before: standardize, top-k PCs on the training sentences, unit mean row norm (basis computed once)
    Z=_base(n)[:,:k]; return Z/np.sqrt((Z[tr]**2).sum(1).mean())
def bond(A,B):
    U,s,Vt=np.linalg.svd(A.T@B/len(A)); return int(np.sign(np.linalg.det(U@Vt))), float(s[-1]), float(s[0])
def ground(names,sg,J=None):
    """min over gauges (first model fixed) of the number (or weight) of broken bonds; returns energy, broken edges"""
    best=None
    for o in itertools.product([1,-1],repeat=len(names)-1):
        o=dict(zip(names,(1,)+o)); bad=[e for e in sg if sg[e]!=o[e[0]]*o[e[1]]]
        E=len(bad) if J is None else sum(J[e] for e in bad)
        if best is None or E<best[0]-1e-12: best=(E,bad)
    return best
def frustrated(names,sg,edges=None):
    tri=[t for t in itertools.combinations(names,3) if edges is None or all(e in edges for e in itertools.combinations(t,2))]
    return sum(sg[(t[0],t[1])]*sg[(t[1],t[2])]*sg[(t[0],t[2])]<0 for t in tri), len(tri)
rng=np.random.RandomState(1); NB=100; boots=[rng.choice(tr,len(tr)) for _ in range(NB)]
short=lambda n:n.replace('-intermediate-step-1431k-3T','')
for label,names in (('7 models',SEVEN),('10 models',TEN)):
    print(f"\n######## {label}")
    for k in (4,6,8,12,16,24,32,64):
        Z={n:prep(n,k) for n in names}; E=list(itertools.combinations(names,2))
        sg={};J={};rel={}
        for a,b in E: s,smin,s1=bond(Z[a][tr],Z[b][tr]); sg[(a,b)]=s; J[(a,b)]=smin; rel[(a,b)]=smin/s1
        # temperature: bootstrap sign flips
        pf={e:0 for e in E}; Eb=[]
        for i in boots:
            sb={e:bond(Z[e[0]][i],Z[e[1]][i])[0] for e in E}
            for e in E: pf[e]+=sb[e]!=sg[e]
            Eb.append(ground(names,sb)[0])
        pf={e:v/NB for e,v in pf.items()}
        nf,nt=frustrated(names,sg); E0,bad0=ground(names,sg); Ew,badw=ground(names,sg,J)
        # weak-bond null: shuffle strengths across edges, keep signs
        Jv=np.array([J[e] for e in E]); null=[]
        for _ in range(300):
            Jp=dict(zip(E,rng.permutation(Jv))); null.append(ground(names,sg,Jp)[0])
        pnull=float(np.mean(np.array(null)<=Ew+1e-12))
        pct=[float((Jv<J[e]).mean()) for e in badw]
        conf={e for e in E if pf[e]<=0.05}; nfc,ntc=frustrated(names,sg,conf)
        Ec=ground(names,{e:sg[e] for e in conf})[0] if conf else 0
        rho=spearmanr([J[e] for e in E],[pf[e] for e in E])[0]
        hot_in_frus=[any(pf[e]>0.05 for e in itertools.combinations(t,2)) for t in itertools.combinations(names,3) if sg[(t[0],t[1])]*sg[(t[1],t[2])]*sg[(t[0],t[2])]<0]
        print(f"k={k:>2} | frustrated triangles {nf}/{nt} | ground state: {E0} broken bonds (weighted: {len(badw)}) | "
              f"weighted energy {Ew:.4f} vs shuffled-strength null median {np.median(null):.4f} (p={pnull:.3f}); "
              f"broken bonds sit at strength percentile {[round(p,2) for p in pct]}")
        print(f"      temperature: Spearman(strength, flip rate) {rho:+.2f} | confident bonds {len(conf)}/{len(E)} | "
              f"frustrated triangles among fully-confident ones {nfc}/{ntc}, confident ground-state energy {Ec} | "
              f"frustrated triangles holding a hot bond {sum(hot_in_frus)}/{len(hot_in_frus)} | bootstrap ground-state energy mean {np.mean(Eb):.2f} [min {min(Eb)}, max {max(Eb)}]")
        if k==8 and label=='7 models':
            for e in badw: print(f"      broken: {short(e[0])} ~ {short(e[1])}  J={J[e]:.4f} (rel {rel[e]:.3f})  flip rate {pf[e]:.2f}")
