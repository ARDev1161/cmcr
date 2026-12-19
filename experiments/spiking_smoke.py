"""Paired toy test of a trainable LIF reservoir; nothing is connected to a robot."""
import argparse
import json
import math

import torch
from torch import nn
from torch.nn import functional as F

from cmcr.core import sphere


class HardSpike(torch.autograd.Function):
    @staticmethod
    def forward(ctx, x):
        ctx.save_for_backward(x)
        return (x > 0).to(x.dtype)

    @staticmethod
    def backward(ctx, grad):
        x, = ctx.saved_tensors
        # Surrogate derivative: forward spike is independent of this smoothing.
        return grad / (1 + 8*x.abs()).square()


def episodes(seed, groups, *, extended=False):
    rng = torch.Generator().manual_seed(seed)
    ticks = 48 if extended else 32
    # All four bit combinations share exactly the same noise and timing.
    a_at = torch.randint(2, 7, (groups,), generator=rng)
    b_at = torch.randint(14, 21, (groups,), generator=rng)
    amp = .85 + .3*torch.rand((groups, 2), generator=rng)
    noise = torch.randn((groups, ticks, 2), generator=rng)*.025
    x = noise[:,None].expand(-1,4,-1,-1).clone()
    a_bits = torch.tensor([-1.,-1.,1.,1.])
    b_bits = torch.tensor([-1.,1.,-1.,1.])
    for i in range(groups):
        for channel, at, bits in ((0,a_at,a_bits),(1,b_at,b_bits)):
            x[i,:,at[i]:at[i]+2,channel] += amp[i,channel]*bits[:,None]
    return x.reshape(-1,ticks,2), (a_bits!=b_bits).float().repeat(groups)


class LIFSphere(nn.Module):
    def __init__(self, seed, train_rec, *, bias_level=.08):
        super().__init__()
        n,k = 128,8
        positions, inds, weights = sphere(n,k,seed=seed)
        centers = torch.tensor([[1,1,1],[-1,-1,1],[1,-1,-1],[-1,1,-1]],dtype=positions.dtype)/math.sqrt(3)
        close = torch.argsort(centers@positions.T, dim=1, descending=True, stable=True)
        ports, taps = close[:,:7], close[:2,11:21].flatten()
        if torch.isin(taps,ports.flatten()).any() or taps.unique().numel()!=taps.numel():
            raise ValueError("unexpected intersecting readout")
        selector = torch.zeros(14,n)
        selector[torch.arange(14),ports[:2].flatten()] = 1.
        rng = torch.Generator().manual_seed(seed+190)
        self.register_buffer('indices',inds)
        self.register_buffer('ports',ports)
        self.register_buffer('taps',taps)
        self.register_buffer('selector',selector)
        self.register_buffer('leak',.82+.14*torch.rand(n,generator=rng))
        self.register_buffer('bias',torch.full((n,),bias_level))
        self.rec = nn.Parameter(weights.clone()*2.2,requires_grad=train_rec)
        self.encoder = nn.Parameter(torch.randn((2,7),generator=rng)*.28)
        with torch.random.fork_rng():
            torch.manual_seed(seed+260)
            self.decoder = nn.Sequential(nn.Linear(taps.numel(),24),nn.SiLU(),nn.Linear(24,1))

    def forward(self, x, stats=False):
        u = (x[:,:,:,None]*self.encoder).flatten(2) @ self.selector
        v = torch.zeros_like(u[:,0]); spikes = torch.zeros_like(v); trace = torch.zeros_like(v)
        total = torch.zeros((),device=x.device); ever = torch.zeros(v.shape[-1],dtype=torch.bool,device=x.device)
        rec = .68*torch.tanh(self.rec)
        for at in range(x.shape[1]):
            # Accumulate from the previous tick, not the just-emitted spike.
            excitation = (spikes[:,self.indices]*rec).sum(-1)
            v = self.leak*v + u[:,at] + excitation + self.bias
            spikes = HardSpike.apply(v-.55)
            v = v - .55*spikes.detach()
            trace = .94*trace + .06*spikes
            if stats:
                with torch.no_grad():
                    total += spikes.sum()
                    ever |= torch.any(spikes>0,dim=0)
        y = self.decoder(5*trace[:,self.taps]).squeeze(-1)
        if not stats:
            return y
        return y, {'spike_rate':(total/(x.shape[0]*x.shape[1]*v.shape[-1])).item(),
                   'active_neuron_fraction':ever.float().mean().item()}


@torch.no_grad()
def evaluate(model, x, y):
    model.eval()
    rows=[]
    for v,want in zip(x.split(48),y.split(48),strict=True):
        pred, act = model(v,stats=True)
        rows.append((int(((pred>0)==want.bool()).sum()),len(want),act))
    result={'correct':sum(r[0] for r in rows),'episodes':len(y)}
    result['accuracy']=result['correct']/result['episodes']
    for key in ('spike_rate','active_neuron_fraction'):
        result[key]=sum(r[1]*r[2][key] for r in rows)/len(y)
    result['mean_hz_per_neuron']=100*result['spike_rate']
    return result


def run(seed, train_rec, steps):
    model=LIFSphere(seed,train_rec)
    initial=model.rec.detach().clone()
    opt=torch.optim.Adam((p for p in model.parameters() if p.requires_grad),lr=.012)
    losses=[]
    for i in range(steps):
        x,y=episodes(10_000+1000*seed+i,10)
        opt.zero_grad(set_to_none=True)
        loss=F.binary_cross_entropy_with_logits(model(x),y)
        if not bool(torch.isfinite(loss)):
            raise FloatingPointError(f'nonfinite loss at {i}')
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 2.)
        opt.step()
        losses.append(loss.item())
    test,y=episodes(100_000+seed,64)
    delayed,yd=episodes(200_000+seed,64,extended=True)
    a_only=test.clone();a_only[:,:,1]=0
    b_only=test.clone();b_only[:,:,0]=0
    audit={k:evaluate(model,x,t) for k,x,t in
           [('full',test,y),('delayed',delayed,yd),('a_only',a_only,y),('b_only',b_only,y)]}
    assert audit['a_only']['accuracy']==audit['b_only']['accuracy']==.5
    nchanged=int(torch.count_nonzero(model.rec.detach()!=initial))
    if bool(nchanged)!=train_rec:
        raise AssertionError('recurrent trainability control')
    return {'seed':seed,'arm':'joint' if train_rec else 'frozen',
            'train_steps':steps,'train_start_bce':sum(losses[:10])/min(10,steps),
            'train_end_bce':sum(losses[-10:])/min(10,steps),
            'changed_recurrent_weights':nchanged,'eval':audit}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--steps',type=int,default=160)
    p.add_argument('--seeds',type=int,nargs='+',default=[0,1,2])
    p.add_argument('--reverse',action='store_true')
    args=p.parse_args()
    if args.steps<1 or not args.seeds or len(set(args.seeds))!=len(args.seeds):
        p.error('unique seeds and steps >= 1 required')
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    pairs=[(s,b) for s in args.seeds for b in (False,True)]
    if args.reverse:pairs.reverse()
    values=[run(s,b,args.steps) for s,b in pairs]
    print(json.dumps(dict(torch=torch.__version__,dt_ms=10,n=128,k=8,rows=sorted(values,key=lambda x:(x['seed'],x['arm']))),sort_keys=True,indent=2))


if __name__=='__main__':
    main()
