# Plato's Key holonomy, full version: every triangle of models, bootstrap error bars, matched noise floor.
# Holonomy H = R_AB R_BC R_CA (orthogonal Procrustes maps, fitted on training sentences, in each model's top-k PCA basis).
# d(H) = ||H - I||_F / sqrt(2k): 0 = the loop closes exactly, ~1 = a random rotation.
# Noise floor: the trivial loop A->B->A with the two maps fitted on independent bootstrap samples (same size).
import glob, json, itertools, numpy as np
from scipy.linalg import orthogonal_procrustes as OP
rng=np.random.RandomState(1)
files=sorted(glob.glob("H_*.npy")); names=[f[2:-4] for f in files]; raw={n:np.load(f) for n,f in zip(names,files)}
N=len(next(iter(raw.values()))); perm=np.random.RandomState(0).permutation(N); tr,te=perm[:2000],perm[2000:]
B=20
def prep(H,k):
    mu=H[tr].mean(0); sd=H[tr].std(0)+1e-6; Z=(H-mu)/sd; V=np.linalg.svd(Z[tr],full_matrices=False)[2][:k].T; Z=Z@V
    return Z/np.sqrt((Z[tr]**2).sum(1).mean())
def R(A,C,idx): return OP(A[idx],C[idx])[0]
def dist(H): return np.linalg.norm(H-np.eye(len(H)))/np.sqrt(2*len(H))
def r2(A,C,Rm): P=A[te]@Rm; return 1-((P-C[te])**2).sum()/((C[te]-C[te].mean(0))**2).sum()
out={"models":names,"results":{}}
print("models:",names)
for k in (8,16,32,64,128):
    Z={n:prep(raw[n],k) for n in names}; res={}
    for a,b,c in itertools.combinations(names,3):
        A,Bm,C=Z[a],Z[b],Z[c]; hol=[];flo=[]
        for _ in range(B):
            s1,s2,s3,s4=(rng.choice(tr,len(tr)) for _ in range(4))
            hol.append(dist(R(A,Bm,s1)@R(Bm,C,s2)@R(C,A,s3)))
            X,Y=[(A,Bm),(Bm,C),(C,A)][_%3]; flo.append(dist(R(X,Y,s1)@R(Y,X,s4)))
        e=[r2(A,Bm,R(A,Bm,tr)),r2(Bm,C,R(Bm,C,tr)),r2(C,A,R(C,A,tr))]
        Hf=R(A,Bm,tr)@R(Bm,C,tr)@R(C,A,tr); ang=np.degrees(np.abs(np.angle(np.linalg.eigvals(Hf))))
        hm,hs,fm,fs=np.mean(hol),np.std(hol),np.mean(flo),np.std(flo); z=(hm-fm)/np.sqrt(hs**2+fs**2+1e-12)
        res[f"{a}|{b}|{c}"]=dict(holonomy=hm,holonomy_sd=hs,floor=fm,floor_sd=fs,z=z,excess=hm-fm,median_angle=float(np.median(ang)),edge_r2=e,mean_r2=float(np.mean(e)))
        print(f"k={k:3d} {a:>16s} {b:>16s} {c:>16s}  holonomy {hm:.3f}±{hs:.3f}  floor {fm:.3f}±{fs:.3f}  z={z:5.1f}  median twist {np.median(ang):4.1f}°  mean edge R² {np.mean(e):.2f}",flush=True)
    xs=[v["mean_r2"] for v in res.values()]; ys=[v["excess"] for v in res.values()]
    if len(xs)>=4: print(f"k={k}: correlation(excess twist, mean edge R²) = {np.corrcoef(xs,ys)[0,1]:+.2f} over {len(xs)} triangles",flush=True)
    out["results"][k]=res
json.dump(out,open("holonomy2.json","w"),indent=1,default=float)
