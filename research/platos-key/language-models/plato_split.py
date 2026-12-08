# Is the mod-3 transfer real? Controls: (b) rotation fitted on shuffled pairs; (c) rotation fitted only on non-number prompts.
exec(open('plato_big.py').read().split("out={}")[0])
from scipy.linalg import orthogonal_procrustes
LA={'mid':12,'late':20};LB={'mid':11,'late':18};res={}
num=np.array([i for i,(k,_,_) in enumerate(items) if k=="num"]);oth=np.array([i for i,(k,_,_) in enumerate(items) if k!="num"])
for layer in ('mid','late'):
    A=states("Qwen/Qwen2.5-0.5B",LA[layer]);B=states("TinyLlama/TinyLlama-1.1B-intermediate-step-1431k-3T",LB[layer])
    A=(A-A.mean(0))/(A.std(0)+1e-6);B=(B-B.mean(0))/(B.std(0)+1e-6)
    ua=np.linalg.svd(A,full_matrices=False)[2][:256].T;ub=np.linalg.svd(B,full_matrices=False)[2][:256].T;A=A@ua;B=B@ub
    for seed in range(5):
        rs=np.random.RandomState(seed);perm=rs.permutation(num);tr,fitn,te=perm[:100],perm[100:200],perm[200:]
        fit_std=np.concatenate([fitn,oth])      # rotation never sees the probe's training prompts
        R_std,_=orthogonal_procrustes(A[fit_std],B[fit_std])
        R_shuf,_=orthogonal_procrustes(A[fit_std],B[rs.permutation(fit_std)])
        R_oth,_=orthogonal_procrustes(A[oth],B[oth])            # never sees a number prompt
        for feat in ("computed: n mod 3","computed: n > 550","surface: last digit"):
            y=lambda ids:np.array([items[i][2][feat] for i in ids])
            pB=LogisticRegression(max_iter=3000,C=0.5).fit(B[tr],y(tr));pA=LogisticRegression(max_iter=3000,C=0.5).fit(A[tr],y(tr))
            r=dict(qwen_own=pA.score(A[te],y(te)),tiny_own=pB.score(B[te],y(te)),std=pB.score(A[te]@R_std,y(te)),shuffled=pB.score(A[te]@R_shuf,y(te)),no_numbers=pB.score(A[te]@R_oth,y(te)))
            res.setdefault(f"{layer} | {feat}",[]).append(r)
for k,v in res.items():
    m={a:np.mean([r[a] for r in v]) for a in v[0]};print(f"{k:32s} "+" | ".join(f"{a} {b:.2f}" for a,b in m.items()),flush=True)
