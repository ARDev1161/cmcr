# M0-A core preview

This first slice implements the §2 first-order fixed-clock update from [M0 design](m0-design.md) and the local spherical graph, not a hypothesis test. Inputs to this kernel are already aligned vectors in node space; timestamped ingress, modalities, readout fitting, checkpoint files and trained baselines are separate work.

- Fixed in-degree local neighbors on Fibonacci points, using a CPU spatial tree and nearest chord distance (monotonic with geodesic distance). No self-loops, no dense adjacency, no long-range edges in this preview. Memory for indices and recurrence weights is O(Nk).
- Seeded signed weights decay with geodesic distance, divided by maximum absolute row sum. Gains below 1 use the conservative induced-norm reference; these gains are not spectral-radius-normalized gains in the research protocol. The model does not assume gains above 1 contract.
- Tick k advances the state from k⋅dt to (k+1)⋅dt under the given finite forcing vector, or zero when absent. Every step advances the tick; no implicit reset. Explicit snapshots clone state; same-config reset with state and integer tick permits in-memory continuation. No external sensors, agents or actuators.

Run from the repository root (Python 3.11+ with PyTorch, NumPy and SciPy; select the appropriate wheel for your machine):
```sh
PYTHONPATH=src python -m unittest discover -s tests -v
PYTHONPATH=src python -m cmcr.probe --nodes 4096 --ticks 60000
```

The probe injects one synthetic pulse, then measures state through silence; it does not evaluate learned memory, resonance, geometry advantage, target hardware or real-time guarantees. Timing is deliberately not a test criterion.

## Verified reference observations

One CPU thread; Python 3.12.16, PyTorch 2.9.1+cpu, NumPy 2.5.5 and SciPy 1.18.1.

| Nodes | Edges | Simulated duration | Finite steps | Maximum absolute state |
|---:|---:|---:|---:|---:|
| 4,096 | 98,304 | 600 s | 60,000 / 60,000 | 0.236395 |
| 16,384 | 393,216 | 10 s | 1,000 / 1,000 | 0.236395 |

Gain 0.8 under max-row-sum normalization; seed 0, dt 10 ms and nominal tau range 0.02–10 s. At 4,096 nodes the state L2 norm fell from 1.124 after the pulse to 0.00100 after 10 simulated seconds. This is finite passive decay in one numerical configuration, not useful memory, real-time behavior or evidence of a spherical advantage.
