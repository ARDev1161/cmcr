"""Offline CPU impulse/quiet smoke; reports descriptive timings, not acceptance."""

import argparse
import json
import platform
import time

import numpy as np
import scipy
import torch

from .core import Reservoir, sphere


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--nodes', type=int, default=4096)
    p.add_argument('--degree', type=int, default=24)
    p.add_argument('--ticks', type=int, default=60000)
    p.add_argument('--seed', type=int, default=0)
    a = p.parse_args()
    if a.ticks < 1 or not 0 < a.degree < a.nodes or a.seed < 0:
        p.error('require ticks >= 1, 0 < degree < nodes and seed >= 0')
    torch.set_num_threads(1)
    pos, idx, w = sphere(a.nodes, a.degree, seed=a.seed)
    g = torch.Generator().manual_seed(a.seed)
    tau = torch.exp(torch.empty(a.nodes).uniform_(np.log(.02), np.log(10.), generator=g))
    core = Reservoir(idx,w,tau,dt=.01,gain=.8)
    input_at_zero = (pos[:,2] > .9).to(torch.float32)*.7
    out = []
    p50 = []
    finite = True
    max_abs = 0.
    for i in range(a.ticks):
        start = time.perf_counter_ns()
        state = core.step(input_at_zero if i == 0 else None)
        p50.append(time.perf_counter_ns()-start)
        finite = finite and bool(torch.isfinite(state).all())
        max_abs = max(max_abs, state.abs().max().item())
        if i in {0, 1, 9, 99, 999, 9999, a.ticks-1}:
            out.append({'tick':core.tick,'l2':state.norm().item()})
    print(json.dumps({'nodes':a.nodes,'degree':a.degree,'edges':idx.numel(),
                      'seed':a.seed,'gain':.8,'dt_s':.01,'seconds':core.seconds,
                      'row_l1_max':w.abs().sum(dim=1).max().item(),
                      'tau_s':[tau.min().item(),tau.max().item()],
                      'max_abs':max_abs,'all_steps_finite':finite,'trace':out,
                      'tick_ms':dict(zip(('p50','p95','p99'),(np.percentile(p50,[50,95,99])/1e6).tolist())),
                      'device':'cpu','torch_threads':torch.get_num_threads(),
                      'versions':[platform.python_version(),torch.__version__,np.__version__,scipy.__version__]},
                     indent=2,allow_nan=False))
    return 0 if finite and 0 < max_abs <= 1 else 1


if __name__ == '__main__':
    raise SystemExit(main())
