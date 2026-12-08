# Near-duplicate sentences, made by code (no hand labelling): for 300 held-out sentences, 5 small edits each.
import numpy as np
texts=open("texts.txt").read().split("\n"); N=len(texts)
perm=np.random.RandomState(0).permutation(N); te=perm[2000:]; rng=np.random.RandomState(7)
vocab=[w for t in texts for w in t.split() if w.isalpha() and len(w)>3]
base=rng.choice(te,300,replace=False); out=[]; idx=[]
for b in base:
    w=texts[b].split(); vs=[]
    i=rng.randint(1,len(w)-2); v=w[:]; v[i],v[i+1]=v[i+1],v[i]; vs.append(v)                 # swap two neighbours
    i=rng.randint(1,len(w)-1); vs.append(w[:i]+w[i+1:])                                     # delete one word
    i=rng.randint(1,len(w)-1); v=w[:]; v[i]=vocab[rng.randint(len(vocab))]; vs.append(v)    # replace one word
    i=rng.randint(1,len(w)-1); vs.append(w[:i+1]+[w[i]]+w[i+1:])                            # repeat one word
    i=rng.randint(1,len(w)-5); vs.append(w[:i]+w[i:i+4][::-1]+w[i+4:])                      # reverse four words
    for v in vs: out.append(" ".join(v)); idx.append(int(b))
open("variants.txt","w").write("\n".join(out)); np.save("variants_base.npy",np.array(idx)); print(len(out),"variants of",len(base),"sentences")
