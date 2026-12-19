"""Same-graph four-cue screen: ordinary versus local directional routing."""
import argparse
from functools import lru_cache
import json
import math
import time

import numpy as np
from scipy.spatial import ConvexHull
import torch
from torch import nn
from torch.nn import functional as F

from .spiking_smoke import HardSpike


@lru_cache(maxsize=5)
def mesh(freq):
    if type(freq) is not int or not 1 <= freq <= 32:
        raise ValueError('frequency out of range')
    g=(1+math.sqrt(5))/2
    v=np.array([(a,b,c) for s in (-1,1) for k in (-g,g)
                for a,b,c in ((0,s,k),(s,k,0),(k,0,s))])
    faces=sorted(tuple(sorted(f)) for f in ConvexHull(v).simplices)
    node={}; pts=[]; adj=[]
    for face in faces:
        loc={}
        for a in range(freq+1):
            for b in range(freq+1-a):
                c=freq-a-b
                key=tuple((i,w) for i,w in zip(face,(a,b,c)) if w)
                if key not in node:
                    q=sum((v[i]*w for i,w in key),np.zeros(3))
                    node[key]=len(pts);pts.append(q/np.linalg.norm(q));adj.append(set())
                loc[a,b]=node[key]
        for (a,b),i in loc.items():
            for t in ((a+1,b),(a,b+1),(a+1,b-1)):
                if t in loc:
                    j=loc[t];adj[i].add(j);adj[j].add(i)
    n=len(pts)
    assert n==10*freq*freq+2 and sum(len(nei)==5 for nei in adj)==12
    assert all(len(nei) in (5,6) for nei in adj)
    adj=[sorted(x) for x in adj]
    idx=torch.tensor([x+[i]*(6-len(x)) for i,x in enumerate(adj)])
    mask=idx!=torch.arange(n)[:,None]
    rev=torch.tensor([[adj[j].index(i) for j in x]+[0]*(6-len(x)) for i,x in enumerate(adj)])
    points=torch.tensor(np.array(pts),dtype=torch.float32)
    d=points[idx]-points[:,None]
    tangent=d-(d*points[:,None]).sum(-1,keepdim=True)*points[:,None]
    tangent=F.normalize(tangent,dim=-1)
    return points,idx,mask,rev,tangent


def route_gains(momentum,basis,mask):
    # Incoming basis points outward; caller has reversed arrival vectors.
    dot=(momentum.unsqueeze(-2)*basis).sum(-1)
    raw=1+.55*dot.clamp(-1,1)
    total=(raw*mask).sum(-1,keepdim=True)
    return raw*mask*mask.sum(-1,keepdim=True)/total


def streams(seed,groups,ticks):
    rng=torch.Generator().manual_seed(seed)
    starts=(2+5*torch.argsort(torch.rand(groups,4,generator=rng),dim=1)
            +torch.randint(0,3,(groups,4),generator=rng))
    noise=torch.randn(groups,ticks,4,generator=rng)*.025
    gain=.8+.4*torch.rand(groups,4,generator=rng)
    signs=(torch.arange(16)[:,None]>>torch.arange(4)[None,:])&1
    x=noise[:,None].expand(-1,16,-1,-1).clone()
    for k in range(groups):
        for ch in range(4):
            a=int(starts[k,ch]);x[k,:,a:a+2,ch]+=(2*signs[:,ch]-1).float()[:,None]*gain[k,ch]
    return x.reshape(-1,ticks,4),signs.float().repeat(groups,1)


class Sphere(nn.Module):
    def __init__(self,freq,seed,routed):
        super().__init__()
        pts,idx,mask,rev,axis=mesh(freq)
        centers=torch.tensor([[1,1,1],[-1,-1,1],[1,-1,-1],[-1,1,-1]])/math.sqrt(3)
        angle=torch.acos((centers@pts.T).clamp(-1,1))
        ports=angle.argsort(dim=1,stable=True)[:,:7]
        gap=angle<=angle.gather(1,ports[:,-1:])+.06
        cost=(angle-.65).abs().masked_fill(gap,float('inf'))
        taps=cost.argsort(dim=1,stable=True)[:,:12].reshape(-1)
        if torch.isin(taps,ports.flatten()).any() or taps.unique().numel()!=48 or ports.unique().numel()!=28:
            raise ValueError('input/readout patches intersect')
        patch=torch.zeros(28,len(pts))
        patch[torch.arange(28),ports.flatten()]=1
        self.register_buffer('ports',ports);self.register_buffer('taps',taps)
        self.register_buffer('patch',patch)
        self.register_buffer('idx',idx);self.register_buffer('rev',rev)
        self.register_buffer('edge',mask);self.register_buffer('axis',axis)
        gen=torch.Generator().manual_seed(seed+281)
        self.register_buffer('leak',.82+.14*torch.rand(len(pts),generator=gen))
        self.weight=nn.Parameter(torch.randn(len(pts),6,generator=gen)*.34)
        self.enc=nn.Parameter(torch.randn(4,7,generator=gen)*.35)
        with torch.random.fork_rng():
            torch.manual_seed(seed+138)
            self.decode=nn.Sequential(nn.Linear(48,36),nn.SiLU(),nn.Linear(36,4))
        self.routed=routed

    def forward(self,x,report=False):
        u=(x[:,:,:,None]*self.enc).flatten(2)@self.patch
        v=torch.zeros_like(u[:,0]);s=torch.zeros_like(v);z=torch.zeros_like(v)
        weights=.58*torch.tanh(self.weight)*self.edge
        pos=weights.clamp_min(0); neg=weights.clamp_max(0)
        gains=self.edge.expand(x.shape[0],-1,-1)
        mom=torch.zeros_like(v)[...,None].expand(-1,-1,3);mass=torch.zeros_like(v)
        spikes=0.
        for t in range(u.shape[1]):
            inflow=s[:,self.idx]
            excitation=inflow*(pos*gains[:,self.idx,self.rev]+neg) if self.routed else inflow*weights
            v=self.leak*v+u[:,t]+excitation.sum(-1)+.072
            s=HardSpike.apply(v-.56)
            v=v-.56*s.detach()
            z=.945*z+.055*s
            if self.routed:
                # The arriving positive current defines movement along the opposite
                # of the tangent that points back toward the sending neighbor.
                with torch.no_grad():
                    power=excitation.clamp_min(0)
                    mom=.55*mom-(power[...,None]*self.axis).sum(-2)
                    mass=.55*mass+power.sum(-1)
                    gains=route_gains(mom/mass[...,None].clamp_min(1e-8),self.axis,self.edge)
            if report:
                spikes=spikes+s.detach().sum()
        y=self.decode(5*z[:,self.taps])
        if report:
            return y,float(spikes/s.numel()/u.shape[1]*100)
        return y


@torch.no_grad()
def evaluate(model,x,y):
    correct=0;bits=torch.zeros(4,dtype=torch.int64);hz=[]
    for d,g in zip(x.split(32),y.split(32),strict=True):
        z,r=model(d,report=True)
        match=(z>0)==g.bool()
        bits+=match.sum(0);correct+=int(match.all(1).sum())
        hz.append(r)
    return dict(episodes=len(y),all4=correct,correct_bits=bits.tolist(),mean_spike_hz=sum(hz)/len(hz))


def run(f,seed,routed,steps):
    network=Sphere(f,seed,routed)
    opt=torch.optim.Adam(network.parameters(),lr=.011)
    t=time.process_time()
    for i in range(steps):
        x,y=streams(9000+seed*1000+i,2,28)
        opt.zero_grad(set_to_none=True)
        loss=F.binary_cross_entropy_with_logits(network(x),y)
        if not bool(torch.isfinite(loss)):raise FloatingPointError('non-finite loss')
        loss.backward()
        nn.utils.clip_grad_norm_(network.parameters(),2)
        opt.step()
    train_s=time.process_time()-t
    q,y=streams(100000+seed,24,28); l,ly=streams(200000+seed,24,40)
    def measure(d,w):
        a0=time.process_time(); table=evaluate(network,d,w)
        table['eval_process_s']=time.process_time()-a0
        return table
    out=dict(regular=measure(q,y),late=measure(l,ly))
    dropped=q.clone();dropped[:,:,0]=0.
    out['missing_A']=measure(dropped,y)
    assert out['missing_A']['correct_bits'][0]==len(y)//2
    assert out['missing_A']['all4']<=len(y)//2
    return dict(freq=f,n=10*f*f+2,seed=seed,arm='directional' if routed else 'ordinary',
                train_process_s=train_s,train_steps=steps,eval=out)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--freq',nargs='+',type=int,default=[4,8,16])
    p.add_argument('--seeds',nargs='+',type=int,default=[0,1])
    p.add_argument('--steps',type=int,default=120)
    a=p.parse_args()
    torch.set_num_threads(1);torch.use_deterministic_algorithms(True)
    for f in a.freq:
        for s in a.seeds:
            for b in (False,True):
                print(json.dumps(run(f,s,b,a.steps),sort_keys=True),flush=True)


if __name__=='__main__':
    main()
