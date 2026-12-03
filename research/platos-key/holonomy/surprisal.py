# Per-sentence mean surprisal (nats/token) under a model: how predictable each sentence is to it.
import sys, numpy as np, torch
from transformers import AutoTokenizer, AutoModelForCausalLM
torch.set_num_threads(4); name=sys.argv[1]; texts=open("texts.txt").read().split("\n")
tok=AutoTokenizer.from_pretrained(name); m=AutoModelForCausalLM.from_pretrained(name,dtype=torch.float32).eval(); out=[]
with torch.no_grad():
    for t in texts:
        ids=tok(t,return_tensors="pt",truncation=True,max_length=64).input_ids
        out.append(float(m(ids,labels=ids).loss))
np.save(f"S_{name.split('/')[-1]}.npy",np.array(out)); print("surprisal done",name)
