# Train one UFO-paper configuration with the authors' own code (fl97inc/are-ufos-real) and save the model when it groks.
# Usage: run.py SEED TREATMENT [FAMILY MODALITY] [--max STEPS] [--time N]
# The loop is the authors' train_experiment(), unchanged except that it saves the model state and the grok step.
import sys, time, json, argparse, torch
sys.path.insert(0, "are-ufos-real")
from ufo.matrix import experiment_matrix
from ufo import training as T
from ufo.intracomponent_ufo import IntracomponentUFO
ap=argparse.ArgumentParser(); ap.add_argument("seed",type=int); ap.add_argument("treatment"); ap.add_argument("family",nargs="?"); ap.add_argument("modality",nargs="?")
ap.add_argument("--wd",type=float,default=0.03); ap.add_argument("--max",type=int,default=None); ap.add_argument("--time",type=int,default=0)
ap.add_argument("--threads",type=int,default=1)
a=ap.parse_args(); torch.set_num_threads(a.threads)
cfg=[c for c in experiment_matrix() if c.seed==a.seed and c.treatment==a.treatment and c.weight_decay==a.wd and c.family==a.family and c.modality==a.modality][0]
dev=torch.device("cpu"); data=T.build_data(seed=cfg.data_seed); T.set_seed(cfg.model_seed)
model=T.ArithmeticTransformer().to(dev); opt=T.build_transformer_optimizer(model,cfg.weight_decay,dev)
batches=T.BatchStream(data.train,dev,cfg.batch_seed); ufo=T.build_ufo(cfg,dev)
maxs=a.max or cfg.max_steps; step=0; grok=None; t0=time.time(); hist=[]
for inputs,target in batches:
    step+=1; opt.zero_grad(set_to_none=True)
    elig=(ufo is not None and (not isinstance(ufo,IntracomponentUFO) or ufo.eligible(len(inputs))))
    out=model(inputs,capture=cfg.modality if elig else None); tl,_=T.task_loss_and_accuracy(out,target); lam=0.0
    if elig:
        rec=ufo.transformer_reconstruction(out,inputs); lam=T.lambda_at_step(cfg.lambda_value,step)
        if isinstance(ufo,IntracomponentUFO) and lam>0:
            tl.backward(retain_graph=True); cs=rec.loss_contributions
            for i,c in enumerate(cs): (c*lam).backward(retain_graph=i+1<len(cs))
        else: (tl+rec.loss*lam).backward()
    else: tl.backward()
    opt.step()
    if elig: ufo.update(rec.function_rows if isinstance(ufo,IntracomponentUFO) else rec.normalized_rows)
    T.set_learning_rate(opt,T.learning_rate(step))
    if a.time and step==a.time: print(f"{a.time} steps in {time.time()-t0:.1f}s"); sys.exit()
    if step%1000==0:
        vl,va=T.evaluate(model,data,dev); hist.append((step,va))
        if va>=99.0: grok=step
        print(f"seed {a.seed} {a.treatment} {a.family or ''} {a.modality or ''} step {step} val {va:.1f} ({time.time()-t0:.0f}s)",flush=True)
    if grok is not None or step>=maxs: break
name=f"s{a.seed}_{a.treatment}"+(f"_{a.family}_{a.modality}" if a.family else "")+f"_wd{a.wd:g}"
torch.save(model.state_dict(),f"model_{name}.pt"); json.dump({"grok":grok,"stop":step,"hist":hist,"seconds":time.time()-t0},open(f"run_{name}.json","w"))
print("DONE",name,"grok",grok,"stop",step)
