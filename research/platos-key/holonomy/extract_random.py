# Untrained controls: same architecture and tokenizer, random weights (seeded). Same sentences, same layer depth.
import os, sys, numpy as np, torch
os.environ.setdefault("HF_HUB_OFFLINE","1")
from transformers import AutoTokenizer, AutoConfig, AutoModelForCausalLM
torch.set_num_threads(2); torch.manual_seed(0)
name=sys.argv[1]; texts=open("texts.txt").read().split("\n"); cache=f"H_untrained-{name.split('/')[-1]}.npy"
if os.path.exists(cache): sys.exit()
tok=AutoTokenizer.from_pretrained(name); m=AutoModelForCausalLM.from_config(AutoConfig.from_pretrained(name)).eval()
if tok.pad_token is None: tok.pad_token=tok.eos_token
L=m.config.num_hidden_layers; layer=round(0.65*L); H=[]
with torch.no_grad():
    for i in range(0,len(texts),16):
        b=tok(texts[i:i+16],return_tensors="pt",padding=True,truncation=True,max_length=64)
        h=m(**b,output_hidden_states=True).hidden_states[layer].float(); msk=b["attention_mask"].unsqueeze(-1).float()
        H.append(((h*msk).sum(1)/msk.sum(1)).numpy())
np.save(cache,np.concatenate(H)); print(name,"untrained done",flush=True)
