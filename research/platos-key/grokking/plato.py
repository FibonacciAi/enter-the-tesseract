#!/usr/bin/env python3
"""Plato's key on our own networks.
Sameness: 3 seeds grok (a+b) mod 97. Fit one orthogonal map (Procrustes) between two seeds' embeddings on half the residues,
test nearest-neighbour retrieval on the other half. Then the Schur version: project each seed onto its Fourier modes first.
Difference: 2 seeds learn sign mu(n) (memorise) and 2 seeds learn n mod 3 (structure), same digits. Fit a rotation between the
seeds' hidden layers on 1500 numbers, test retrieval on 1500 unseen numbers.
"""
import numpy as np, torch, torch.nn as nn, json, sys, time
mode=sys.argv[1]; seed=int(sys.argv[2]); torch.manual_seed(seed); np.random.seed(seed); torch.set_num_threads(1)
if mode=="add":
    p=97; P=np.array([(a,b) for a in range(p) for b in range(p)]); y=(P[:,0]+P[:,1])%p
    rs=np.random.RandomState(0); idx=rs.permutation(len(P)); tr=idx[:int(0.3*len(P))]      # same split for all seeds
    E=nn.Embedding(p,128); net=nn.Sequential(nn.Linear(256,512),nn.ReLU(),nn.Linear(512,p))
    ps=list(E.parameters())+list(net.parameters()); o=torch.optim.AdamW(ps,lr=1e-3,weight_decay=1.0,betas=(0.9,0.98))
    X=torch.tensor(P);Y=torch.tensor(y);L=nn.CrossEntropyLoss()
    f=lambda x: net(torch.cat([E(x[:,0]),E(x[:,1])],1))
    for st in range(14000):
        o.zero_grad(); l=L(f(X[tr]),Y[tr]); l.backward(); o.step()
    with torch.no_grad(): te=(f(X).argmax(1)==Y).float().mean().item()
    np.save(f"add_E_{seed}.npy",E.weight.detach().numpy()); print("add",seed,"all-pairs acc",round(te,4))
else:
    N=1<<16; mu=np.ones(N,int); mu[0]=0
    for q in range(2,N):
        if all(q%r for r in range(2,int(q**0.5)+1)):
            mu[q::q]*=-1
            if q*q<N: mu[q*q::q*q]=0
    sf=np.where(mu!=0)[0]; sf=sf[sf>1]; bits=((sf[:,None]>>np.arange(16))&1).astype(np.float32)
    lab=((mu[sf]+1)//2) if mode=="mu" else (sf%3)
    rs=np.random.RandomState(0); ii=rs.permutation(len(sf)); a=ii[:len(sf)//2]; probe=ii[len(sf)//2:][:3000]
    body=nn.Sequential(nn.Linear(16,512),nn.ReLU(),nn.Linear(512,512),nn.ReLU()); head=nn.Linear(512,int(lab.max())+1)
    o=torch.optim.AdamW(list(body.parameters())+list(head.parameters()),lr=1e-3,weight_decay=0.1);L=nn.CrossEntropyLoss()
    Xb=torch.tensor(bits);Yb=torch.tensor(lab.astype(np.int64))
    for st in range(4000):
        bi=torch.tensor(np.random.choice(a,4096)); o.zero_grad(); l=L(head(body(Xb[bi])),Yb[bi]); l.backward(); o.step()
    with torch.no_grad(): H=body(Xb[probe]).numpy(); acc=(head(body(Xb[probe])).argmax(1)==Yb[probe]).float().mean().item()
    np.save(f"{mode}_H_{seed}.npy",H); print(mode,seed,"held-out acc",round(acc,4))
