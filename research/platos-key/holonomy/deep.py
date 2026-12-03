# Deeper Plato's Key tests on the model zoo.
# 1. Untrained controls (random weights): do they fall into the shared space too?
# 2. Hard matching: pick the right sentence among its 25 closest look-alikes (chance 4%), not among 1000.
# 3. Size: does a model fit the shared space better as it grows?
# 4. What twists: which shared directions the models disagree on, and which code-computed sentence features load on them.
import glob, re, json, numpy as np
from scipy.linalg import orthogonal_procrustes as OP
from scipy.stats import spearmanr
texts=open("texts.txt").read().split("\n")
SIZE={"gpt2":124,"pythia-160m":160,"SmolLM2-360M":362,"gpt2-medium":355,"pythia-410m":405,"Qwen2.5-0.5B":494,"TinyLlama-1.1B-intermediate-step-1431k-3T":1100,"pythia-1.4b":1400,"Qwen2.5-1.5B":1540,"SmolLM2-1.7B":1710}
tr_names=[f[2:-4] for f in sorted(glob.glob("H_*.npy")) if "untrained" not in f]; un_names=[f[2:-4] for f in sorted(glob.glob("H_untrained-*.npy"))]
raw={n:np.load(f"H_{n}.npy") for n in tr_names+un_names}
N=len(texts); perm=np.random.RandomState(0).permutation(N); tr,te=perm[:2000],perm[2000:]
def prep(H,k):
    mu=H[tr].mean(0); sd=H[tr].std(0)+1e-6; Z=(H-mu)/sd; Vt=np.linalg.svd(Z[tr],full_matrices=False)[2]; Z=Z@Vt[:k].T
    return Z/np.sqrt((Z[tr]**2).sum(1).mean())
def gpa(Xs,it=40):
    S=Xs[0][tr].copy()
    for _ in range(it): Qs=[OP(X[tr],S)[0] for X in Xs]; S=np.mean([X[tr]@Q for X,Q in zip(Xs,Qs)],0)
    Qs=[OP(X[tr],S)[0] for X in Xs]; return np.mean([X@Q for X,Q in zip(Xs,Qs)],0),Qs
def unit(A): return A/np.linalg.norm(A,axis=1,keepdims=True)
def easy(P,T): return float(np.mean(np.argmax(unit(P)@unit(T).T,1)==np.arange(len(P))))
def hard(P,T,m=25):   # candidates = the m sentences closest to the true target (itself included)
    Tu=unit(T);Pu=unit(P);nb=np.argsort(-(Tu@Tu.T),1)[:,:m];sc=np.einsum('id,ijd->ij',Pu,Tu[nb]);return float(np.mean(nb[np.arange(len(P)),np.argmax(sc,1)]==np.arange(len(P))))
def r2(P,T): return float(1-((P-T)**2).sum()/((T-T.mean(0))**2).sum())
out={}
for k in (32,64):
    Z={n:prep(raw[n],k) for n in raw}; res={}
    # leave-one-out for trained models
    for h in tr_names:
        others=[m for m in tr_names if m!=h]; S,_=gpa([Z[m] for m in others]); R=OP(Z[h][tr],S[tr])[0]; P=Z[h][te]@R
        res[h]=dict(size=SIZE.get(h),easy=easy(P,S[te]),hard=hard(P,S[te]),r2=r2(P,S[te]))
    S,Qs=gpa([Z[m] for m in tr_names])
    for u in un_names:
        R=OP(Z[u][tr],S[tr])[0];P=Z[u][te]@R;res[u]=dict(size=None,easy=easy(P,S[te]),hard=hard(P,S[te]),r2=r2(P,S[te]))
    # shuffled-pair floor for the hard test
    rs=np.random.RandomState(3);sh=rs.permutation(tr);R=OP(Z[tr_names[0]][sh],S[tr])[0];P=Z[tr_names[0]][te]@R
    res["shuffled control"]=dict(size=None,easy=easy(P,S[te]),hard=hard(P,S[te]),r2=r2(P,S[te]))
    print(f"\n== k={k}: leave-one-model-out into the shared space of the other trained models (chance: easy 0.001, hard 0.04)")
    for n,v in res.items(): print(f"  {n:>42s} size {str(v['size'] or '-'):>5s}M | easy {v['easy']:.3f} | hard {v['hard']:.3f} | R² {v['r2']:.3f}")
    sz=[(v['size'],v['hard'],v['r2']) for n,v in res.items() if v['size']]
    print(f"  size vs hard-match: Spearman {spearmanr([a for a,_,_ in sz],[b for _,b,_ in sz])[0]:+.2f} ; size vs R²: {spearmanr([a for a,_,_ in sz],[c for _,_,c in sz])[0]:+.2f} (n={len(sz)})")
    # what twists: per-direction disagreement in the shared space's own principal axes
    Ys=[Z[m]@Q for m,Q in zip(tr_names,Qs)]; Vs=np.linalg.svd(S[tr]-S[tr].mean(0),full_matrices=False)[2]
    Sp=S@Vs.T; Yp=[Y@Vs.T for Y in Ys]
    dis=np.array([np.mean([np.var(Y[te][:,j]-Sp[te][:,j]) for Y in Yp])/np.var(Sp[te][:,j]) for j in range(k)])
    order=np.argsort(dis)
    print(f"  disagreement per shared direction (0 = all models agree): flattest {dis[order[:3]].round(3)}, most twisted {dis[order[-3:]].round(3)}, median {np.median(dis):.3f}")
    feats={"length (words)":[len(t.split()) for t in texts],"digits":[sum(c.isdigit() for c in t)/max(1,len(t)) for t in texts],
      "capitals":[sum(c.isupper() for c in t)/max(1,len(t)) for t in texts],"punctuation":[sum(c in ',.;:()"' for c in t)/max(1,len(t)) for t in texts],
      "word length":[np.mean([len(w) for w in t.split()]) if t.split() else 0 for t in texts],"has a year":[1 if re.search(r'\b1[5-9]\d\d\b|\b20[0-2]\d\b',t) else 0 for t in texts],
      "wikitext @-@ marks":[t.count('@') for t in texts],"starts mid-sentence":[1 if t[:1].islower() else 0 for t in texts]}
    def top(js):
        r={}
        for f,v in feats.items():
            v=np.array(v)[te];r[f]=max(abs(spearmanr(Sp[te][:,j],v)[0]) for j in js)
        return r
    tw=top(order[-4:]);fl=top(order[:4])
    print("  feature  |  strongest |Spearman| on the 4 most twisted vs the 4 flattest directions")
    for f in feats: print(f"    {f:22s} twisted {tw[f]:.2f}   flat {fl[f]:.2f}")
    out[k]=dict(models=res,disagreement=dis.tolist(),twisted_features=tw,flat_features=fl)
json.dump(out,open("deep.json","w"),indent=1,default=float)
