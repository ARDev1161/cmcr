"""Four-shell CMCR. Run python -m experiments.strata from the repository root."""
import math
from functools import lru_cache

import numpy as np
from scipy.spatial import ConvexHull
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import shortest_path

# Same vertex numbering as icosphere_routing.mesh, without a torch dependency.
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
    return np.array(pts), adj


def build(mode, seed, freq=8):
    xyz, adj = mesh(freq)
    n = len(xyz)
    rng = np.random.default_rng(seed)
    centers = np.array([[1,1,1],[-1,-1,1],[1,-1,-1],[-1,1,-1]])
    ports = np.argsort(-centers @ xyz.T, kind="stable")[:, :7]
    ports += n * np.arange(4)[:, None]
    local = [(i+s*n,j+s*n) for s in range(4) for i,row in enumerate(adj)
             for j in row if i < j]
    # Three bundles per shell. Hubs reuse endpoints across all three bundles.
    k = n // 20
    picks = [rng.permutation(n)[:3*k].reshape(3,k) for _ in range(4)]
    bridges = []
    for s in range(4):
        for t in range(s+1,4):
            if mode == "aligned":
                a = b = picks[0][(s ^ t)-1]
            elif mode == "distributed":
                a, b = picks[s][t-1], picks[t][s]
            elif mode == "hubs":
                a, b = picks[s][0], picks[t][0][rng.permutation(k)]
            else:
                raise ValueError(mode)
            bridges.extend(zip(a+s*n, b+t*n))
    i,j = np.array(local + bridges).T
    graph = csr_matrix((np.ones(len(i)), (i,j)), shape=(4*n,4*n))
    return graph + graph.T, ports


def run(mode, seed, freq=8):
    graph, ports = build(mode, seed, freq)
    # Read only at the fourth port. Every bit originates on a different shell.
    dist = shortest_path(graph, indices=ports[3], unweighted=True).min(axis=0)
    hops = dist[ports[:3]].min(axis=1)
    rng = np.random.default_rng(1000+seed)
    w = graph.copy()
    rows, cols = w.nonzero()
    local = rows // (graph.shape[0]//4) == cols // (graph.shape[0]//4)
    for mask in (local, ~local):
        w.data[mask] = rng.choice([-1.,1.], size=mask.sum())
    w = w.multiply((1.25/np.sqrt(np.diff(graph.indptr)))[:,None]).tocsr()
    # Balanced factorial combinations, independent noise and gain in each trial.
    y = np.tile(2*((np.arange(8)[:,None] >> np.arange(3)) & 1)-1, (32,1))
    x = np.zeros((graph.shape[0],len(y)))
    gain = rng.uniform(.8,1.2,y.shape)
    scores = []
    for tick in range(24):
        drive = w @ x + rng.normal(0,.003,x.shape)
        for ch, start in enumerate((0,3,6)):
            if start <= tick < start+2:
                drive[ports[ch]] += y[:,ch]*gain[:,ch]
        x = .6*x + .4*np.tanh(drive)
        if tick in (11, 23):
            z = x[ports[3]].T
            train, test = z[:128], z[128:]
            coef = np.linalg.solve(train.T@train + 1e-5*np.eye(7), train.T@y[:128])
            scores.append(((test@coef > 0) == (y[128:] > 0)).mean(axis=0))
    return np.r_[hops.mean(), np.ravel(scores)]


if __name__ == "__main__":
    print("mode, mean bit accuracy (11,23), mean hops, accuracy at ticks 11 and 23 per source (0,1,2)")
    for mode in ("aligned", "distributed", "hubs"):
        results = np.array([run(mode, seed) for seed in range(8)])
        print(mode, results[:,1:].reshape(8,2,3).mean(2).mean(0), results.mean(0).round(4), "sd", results.std(0).round(4))
