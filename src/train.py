"""Episodic reinforcement learning by cross-entropy policy search."""
import numpy as np
from lander import BASE,LOW,HIGH,SCALE,make_cases,rollout
from itertools import product

def tune_baseline():
    """Select conventional gains with a reproducible grid on development cases."""
    cases=make_cases(160,80002)
    grid=[]
    for x,kv,kb,vm,ki in product([.35,.50,.65],[1.7,2.4,3.1],[.16,.25],[.12,.22],[.0,.08,.16]):
        p=BASE.copy()
        p[[0,2,3,5,9]]=[x,kv,kb,vm,ki]
        grid.append(p)
    grid=np.asarray(grid)
    results=rollout(grid,cases,'shaped')
    best=int(results['score'].mean(axis=1).argmax())
    return grid[best]

def train(reward,seed=21,iterations=28,population=48,n_cases=24,initial=None):
    rng=np.random.default_rng(seed)
    mean=BASE.copy() if initial is None else initial.copy()
    std=SCALE.copy()
    history=[]
    # Separate, fixed development scenarios for checkpoint selection, not test.
    dev=make_cases(80, seed+9000)
    best=mean.copy(); best_score=-np.inf
    for i in range(iterations):
        batch=make_cases(n_cases,seed*1000+i)
        samples=np.clip(rng.normal(mean,std,(population,len(mean))),LOW,HIGH)
        samples[0]=mean; samples[1]=best
        out=rollout(samples,batch,reward)
        fitness=out['score'].mean(axis=1)
        elite=samples[np.argsort(fitness)[-max(5,population//6):]]
        mean=.25*mean+.75*elite.mean(axis=0)
        std=np.maximum(.045*SCALE,.25*std+.75*elite.std(axis=0))
        candidates=np.stack([mean,samples[np.argmax(fitness)],best])
        val=rollout(candidates,dev,reward)
        vals=val['score'].mean(axis=1)
        k=int(vals.argmax())
        if vals[k]>best_score:
            best_score=float(vals[k]);best=candidates[k].copy()
        history.append({"iteration":i+1,"train_best":float(fitness.max()),
                        "dev_reward":best_score,"dev_success":float(rollout(best,dev,reward)["success"].mean())})
        print(reward,i+1,round(best_score,2),round(history[-1]['dev_success'],3),flush=True)
    return best,history
