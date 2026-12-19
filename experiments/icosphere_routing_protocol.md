# Icosphere: fixed forward routing versus ordinary local connections

Predefined CPU screen for four asynchronous cues. Frequency 4/8/16 icosphere (162/642/2562 vertices, valence 5 or 6); exact triangular adjacency replaced neither by kNN nor a dense matrix. Four tetrahedral port centers; each uses disjoint input and readout patches. Same graph, time step (10 ms), weights at initialization, encoder/decoder architecture, batches and optimizer for both arms at each size. Both train the active recurrent weights by surrogate BPTT with binary forward spikes.

Ordinary arm: no dynamic gate; weights learned on all present edges. Directional arm: each node tracks recent positive synaptic excitation per incoming direction, including partial cancellation of opposite directions; its outgoing excitatory transmission is stronger along the continuation of that arrival. Gains stay positive, are normalized to mean 1 over real outgoing edges, and are calculated only after available inputs at each tick, for the spike reaching neighbors on the following tick. Direction estimation and gain calculation are fixed, outside the training graph; recurrent weights still receive gradients through delivered signed synaptic inputs. Inhibitory transmission is not gated. No arbitrary direction on conflicting arrivals where the vector cancels.

Each group has all 16 four-bit combinations, sharing a randomly permuted arrival order, timing jitter, nuisance, and gain within that group. Two-tick impulses start in separated slots between 20 and 190 ms. Decoder predicts all four bits from current filtered spike state only, never reads raw historical inputs or timing labels. Primary readout is 280 ms, late holdout 400 ms using the same cues and independently drawn groups. Train cutoff 280 ms only, 120 minibatches of 32 episodes; evaluate paired seeds 0 and 1 at each size, plus the test in which one cue is removed entirely. Primary metric exact all-four reconstruction on a held-out set, secondary bit accuracy, late test, firing, CPU cost (test runtime on this machine only). Chance baseline exact all-four = 6.25% on balanced episodes, each bit 50%. No parameter tuning from held-out results, no real or simulated robot yet, and no assertion about memory beyond the tested pauses.

## Results: CPU screen, not an embedded benchmark

All four cues correct out of 384 episodes per seed (24 independent timing/noise groups, expanded to all 16 patterns). Each cell shows seed 0 / seed 1.

| Nodes | Ordinary, 280 ms | Directional, 280 ms | Ordinary, 400 ms | Directional, 400 ms |
| ---: | ---: | ---: | ---: | ---: |
| 162 | 384 / 384 | 382 / 383 | 378 / 384 | 309 / 362 |
| 642 | 318 / 219 | 309 / 346 | 356 / 340 | 243 / 294 |
| 2562 | 24 / 37 | 27 / 55 | 29 / 48 | 30 / 36 |

Removing cue A always gave exactly 50% A-bit accuracy. The 162-vertex matrix repeated with reversed seed order and reproduced every non-timing result exactly. Timing fields are descriptive CPU process time, not board deadline measurements.

Actual nearest inlet-to-own-readout path lengths (min / median / max across 48 taps): 162 = 1 / 1 / 2 hops; 642 = 3 / 4 / 4; 2562 = 7 / 8 / 10. Angles and patch budgets were approximately matched, not graph hop counts; this is not a causal finding about why large-graph training failed. A fixed-physical-angle and a fixed-hop study should be separate axes.

No CM3588 or Isaac Sim run in this screen. Runtime acceptance on CM3588 is for the complete inference chain (encoders, sparse state step and readout), measured separately from offline training. Measure p50/p95/p99, missed ticks, sustained clocks/temperature, and peak process memory before claiming the 10 ms target.

```sh
PYTHONPATH=src:. OMP_NUM_THREADS=1 python -m unittest discover -s tests -v
PYTHONPATH=src:. OMP_NUM_THREADS=1 python -m experiments.icosphere_routing --freq 4 8 16 --seeds 0 1 --steps 120
```
