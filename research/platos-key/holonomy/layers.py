# Is Qwen2.5-1.5B's low agreement a layer-choice artifact? Mean-pooled states at EVERY layer in one pass,
# then mutual-kNN agreement of each layer with the other nine models (each at its fixed 0.65-depth layer).
import os, sys, time, numpy as np, torch
from transformers import AutoTokenizer, AutoModelForCausalLM
torch.set_num_threads(4)
name=sys.argv[1]; short=name.split('/')[-1]; skip=len(sys.argv)>2 and sys.argv[2]=="nofirst"; out=f"L_{short}{'_nofirst' if skip else ''}.npy"   # nofirst: leave the first token out of the mean (attention-sink check)
texts=open("texts.txt").read().split("\n")
if not os.path.exists(out):
    tok=AutoTokenizer.from_pretrained(name); m=AutoModelForCausalLM.from_pretrained(name,dtype=torch.float32).eval()
    if tok.pad_token is None: tok.pad_token=tok.eos_token
    tok.padding_side="right"; H=[]; t0=time.time()
    with torch.no_grad():
        for i in range(0,len(texts),16):
            b=tok(texts[i:i+16],return_tensors="pt",padding=True,truncation=True,max_length=64); msk=b["attention_mask"].unsqueeze(-1).float()
            if skip: msk[:,0]=0.
            hs=m(**b,output_hidden_states=True).hidden_states
            H.append(np.stack([((h.float()*msk).sum(1)/msk.sum(1)).numpy() for h in hs],0))
            if i%800==0: print(short,i,f"{time.time()-t0:.0f}s",flush=True)
    np.save(out,np.concatenate(H,1).astype(np.float32)); print("saved",out,f"{time.time()-t0:.0f}s",flush=True)
A=np.load(out); N=A.shape[1]; perm=np.random.RandomState(0).permutation(N); tr,te=perm[:2000],perm[2000:]
def std(H): return (H-H[tr].mean(0))/(H[tr].std(0)+1e-6)
def knn(X,k=10):
    U=X/np.linalg.norm(X,axis=1,keepdims=True); G=U@U.T; np.fill_diagonal(G,-9); return np.argsort(-G,1)[:,:k]
def mknn(a,b,k=10): return float(np.mean([len(set(x)&set(y))/k for x,y in zip(a,b)]))
import glob
others=[f[2:-4] for f in sorted(glob.glob("H_*.npy")) if "untrained" not in f and short not in f]
K={o:knn(std(np.load(f"H_{o}.npy"))[te]) for o in others}
L=A.shape[0]-1; fixed=round(0.65*L)
print(f"\n{short}{' (first token left out)' if skip else ''}: mean mutual-kNN with the other {len(others)} models, by layer (fixed layer used so far = {fixed})")
for l in range(1,L+1):
    k=knn(std(A[l])[te]); v=np.mean([mknn(k,K[o]) for o in others]); print(f"  layer {l:>2d}/{L}  {v:.3f}"+("   <- used" if l==fixed else ""),flush=True)
