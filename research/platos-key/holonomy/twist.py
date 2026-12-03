# What do models agree on, and what do they keep private?
# Shared frame: generalised Procrustes of the trained models (top-k PCA each). Axes: PCA of all models' mapped coordinates pooled.
# Agreement of axis j: mean over models of corr(model i's coordinate, the other models' average coordinate) on held-out sentences (no self-inclusion).
# Then: which features (topic = source article, lexical content, position, surprisal) can be read off agreed axes vs private axes.
import glob, json, sys, numpy as np, warnings
from scipy.linalg import orthogonal_procrustes as OP
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.model_selection import cross_val_score, KFold
from sklearn.feature_extraction.text import TfidfVectorizer
warnings.filterwarnings("ignore")
texts=open("texts.txt").read().split("\n"); meta=json.load(open("meta.json")); N=len(texts)
names=[f[2:-4] for f in sorted(glob.glob("H_*.npy")) if "untrained" not in f]
perm=np.random.RandomState(0).permutation(N); tr,te=perm[:2000],perm[2000:]
def prep(H,k):
    mu=H[tr].mean(0); sd=H[tr].std(0)+1e-6; Z=(H-mu)/sd; Vt=np.linalg.svd(Z[tr],full_matrices=False)[2]; Z=Z@Vt[:k].T
    return Z/np.sqrt((Z[tr]**2).sum(1).mean())
def gpa(Xs,it=40):
    S=Xs[0][tr].copy()
    for _ in range(it): Qs=[OP(X[tr],S)[0] for X in Xs]; S=np.mean([X[tr]@Q for X,Q in zip(Xs,Qs)],0)
    return [X@OP(X[tr],S)[0] for X in Xs]
arts=np.array([m["article"] for m in meta]); keep=np.isin(arts,[a for a in set(arts) if (arts==a).sum()>=15])
first=np.array([m["chunk_in_paragraph"]==0 for m in meta],float)
tfidf=TfidfVectorizer(min_df=3,sublinear_tf=True).fit_transform(texts)
S={f[2:-4]:np.load(f) for f in glob.glob("S_*.npy")}
cv=KFold(5,shuffle=True,random_state=0)
def topic(X): return cross_val_score(LogisticRegression(max_iter=2000,C=1.0),X[keep],arts[keep],cv=cv).mean()
def lex(y): return cross_val_score(Ridge(alpha=3.0),tfidf,y,cv=cv,scoring="r2").mean()
def r2feat(X,y): return cross_val_score(Ridge(alpha=1.0),X,y,cv=cv,scoring="r2").mean()
out={"models":names}
for k in (32,):
    Y=gpa([prep(np.load(f"H_{n}.npy"),k) for n in names]); M=len(Y)
    U=np.linalg.svd(np.vstack([y[tr] for y in Y])-np.vstack([y[tr] for y in Y]).mean(0),full_matrices=False)[2]   # pooled axes
    C=[y@U.T for y in Y]
    agree=np.array([np.mean([np.corrcoef(C[i][te][:,j],np.mean([C[l][te][:,j] for l in range(M) if l!=i],0))[0,1] for i in range(M)]) for j in range(k)])
    o=np.argsort(-agree); F,T=o[:8],o[-8:]
    print(f"\n== k={k}, {M} models: agreement per axis (1 = all models identical, 0 = unrelated)")
    print(f"   most agreed {agree[F].round(2)}\n   least agreed {agree[T].round(2)}\n   median {np.median(agree):.2f}; axes with agreement < 0.3: {(agree<0.3).sum()} of {k}")
    Cm=np.mean(C,0); maj=max((arts[keep]==a).mean() for a in set(arts[keep]))
    print(f"   topic (source article, {len(set(arts[keep]))} classes, majority baseline {maj:.2f}) read from consensus coordinates: agreed 8 axes {topic(Cm[:,F]):.2f} | private 8 axes {topic(Cm[:,T]):.2f}")
    per=[]
    for i,n in enumerate(names): per.append(topic(C[i][:,T]))
    print(f"   topic read from each model's OWN private-axis coordinates: mean {np.mean(per):.2f} (range {min(per):.2f}-{max(per):.2f})")
    print(f"   lexical (TF-IDF ridge, CV R²) of consensus coordinate: agreed axes {np.mean([lex(Cm[:,j]) for j in F]):.2f} | private axes {np.mean([lex(Cm[:,j]) for j in T]):.2f}")
    print(f"   paragraph start (first chunk) from consensus: agreed {r2feat(Cm[:,F],first):.3f} | private {r2feat(Cm[:,T],first):.3f}  (R²)")
    res={"agree":agree.tolist()}
    for sname,s in S.items():
        rows=[]
        for i,n in enumerate(names): rows.append((n,r2feat(C[i][:,T],s),r2feat(C[i][:,F],s)))
        print(f"   surprisal under {sname}: predicted from each model's private axes / agreed axes (CV R²)")
        for n,a,b in rows: print(f"      {n:>42s}  private {a:+.3f}   agreed {b:+.3f}")
        res["surprisal_"+sname]=rows
    out[k]=res
json.dump(out,open("twist.json","w"),indent=1,default=float)
