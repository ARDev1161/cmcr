# Evidence and limitations

## Connectivity pilot

[Source and run notes at caaf5b2](https://github.com/ARDev1161/cmcr/tree/caaf5b2434c4a68e72e7538eb362b861749588fa). This earlier experiment connected four 642-cell meshes. Each input occupied a different mesh and the fourth held the readout. The proposed shared wall places all four contacts on its outer surface. The pilot cannot select a wall thickness.

| Bridge placement | Mean minimum hops | Bit accuracy at tick 11 | Tick 23 |
| --- | ---: | ---: | ---: |
| Same angular position | 12.67 | 49.9% | 49.5% |
| Distributed endpoints | 6.38 | 62.8% | 85.4% |
| Reused hub cells | 5.83 | 62.3% | 81.2% |

The pilot used 15,744 directed edges, frozen signed weights, three staggered binary cues and seven readout cells. A ridge decoder was fitted separately at each observation time. Averages cover eight initializations and three bits. Chance is 50% per bit.

Long links helped the readout in this specific test. The shortest path did not give the highest mean accuracy. Variation across seeds and different arrival times limit interpretation. This test does not establish a hub advantage, long-term recall or superiority over a GRU.

## Reproduce in a separate checkout

Run from the repository root with NumPy and SciPy available. The experiment includes no robot dependencies.

```bash
git fetch origin exp/m0-nerve-ring
git worktree add --detach ../cmcr-pilot caaf5b2434c4a68e72e7538eb362b861749588fa
cd ../cmcr-pilot
python -m unittest discover -s tests -p test_strata.py
python -m experiments.strata
```

## Other research branches

- [Sparse core](https://github.com/ARDev1161/cmcr/tree/feat/m0-sparse-core) — early reservoir implementation.
- [Spiking two-cue test](https://github.com/ARDev1161/cmcr/tree/exp/m0-spiking-two-cue) — delayed association with a spiking state.
- [Icosphere routing](https://github.com/ARDev1161/cmcr/tree/exp/m0-icosphere-routing) — local directional communication.

The original M0 documents preserve their pre-experiment scope. Use the [roadmap](development_roadmap.md) for later proposals.
