# Hidden states (mean-pooled, layer ~0.65 depth) for one model on a text file. Usage: extract2.py MODEL TEXTFILE TAG [bf16]
import os, sys, time, numpy as np, torch
from transformers import AutoTokenizer, AutoModelForCausalLM
torch.set_num_threads(4)
name,tf,tag=sys.argv[1],sys.argv[2],sys.argv[3]; bf=len(sys.argv)>4 and sys.argv[4]=="bf16"
out=f"{tag}_{name.split('/')[-1]}.npy"
if os.path.exists(out): print("exists",out); sys.exit()
texts=open(tf).read().split("\n"); tok=AutoTokenizer.from_pretrained(name)
m=AutoModelForCausalLM.from_pretrained(name,dtype=torch.bfloat16 if bf else torch.float32).eval()
if tok.pad_token is None: tok.pad_token=tok.eos_token
tok.padding_side="right"; L=m.config.num_hidden_layers; layer=round(0.65*L); H=[]; t0=time.time()
with torch.no_grad():
    for i in range(0,len(texts),16):
        b=tok(texts[i:i+16],return_tensors="pt",padding=True,truncation=True,max_length=64)
        h=m(**b,output_hidden_states=True).hidden_states[layer].float(); msk=b["attention_mask"].unsqueeze(-1).float()
        H.append(((h*msk).sum(1)/msk.sum(1)).numpy())
        if i%800==0: print(name,tag,i,f"{time.time()-t0:.0f}s",flush=True)
np.save(out,np.concatenate(H)); print(name,tag,"layer",layer,"of",L,f"{time.time()-t0:.0f}s",flush=True)
