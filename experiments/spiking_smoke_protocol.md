# Spiking sphere: delayed two-cue CPU screening

Frozen preview protocol (not M0 acceptance and not Isaac Sim). N=128, 8 local incoming edges per node, two active sites of the tetrahedral layout, distinct readout ring with a gap from each input. LIF neurons emit exact 0/1 spikes; derivative is a smooth fast-sigmoid surrogate in the backward pass only. The readout sees the decaying trace of spikes sampled at the query, on the two rings, not raw history, membrane, or cue timestamps. Keep same 10 ms sample time across arms.

Each jitter/noise draw produces all four combinations of binary cues with the same nuisance sequence. Cue A starts 20–60 ms, cue B 140–200 ms; each lasts 20 ms. Readout after tick 32 (320 ms). Target is XOR. Evaluate new draws from fixed held-out seeds, with identical nuisance for A-only and B-only tests; removing either cue must leave exactly 50% on the paired construction. A farther holdout defers readout 160 ms without moving cues. No training or threshold selection on these test splits. Seed 0, 1 and 2, paired initial weights/minibatches for the two spiking arms.

Compare training the same port/readout weights with (i) frozen recurrent weights and (ii) trainable recurrent weights, holding the LIF state dimension and edge list fixed. Report per-seed accuracy, overall firing rate, fraction of neurons that ever spike on held-out data, and the fixed data split. No inference about topology advantage or transfer beyond the toy. Stop and report infeasibility if trained accuracy or memory is weak; do not quietly search seeds or report only the best. Analog or rewired comparisons require a new preregistered experiment; neither is claimed here. All simulated; no real devices, Isaac jobs or network interfaces.

Run from the checkout root with Python 3.12, CPU PyTorch 2.9.1, NumPy and SciPy:

```sh
PYTHONPATH=src:. OMP_NUM_THREADS=1 python -m unittest discover -s tests -v
PYTHONPATH=src:. OMP_NUM_THREADS=1 python -m experiments.spiking_smoke --steps 160
```

## First observations

Independent test groups: 64 per seed and delay setting, four paired input combinations per group (256 episodes). Exact correctness counts:

| Seed | Frozen, 320 ms | Joint, 320 ms | Frozen, 480 ms | Joint, 480 ms |
|---:|---:|---:|---:|---:|
| 0 | 210 / 256 | 256 / 256 | 148 / 256 | 256 / 256 |
| 1 | 145 / 256 | 256 / 256 | 123 / 256 | 237 / 256 |
| 2 | 256 / 256 | 256 / 256 | 191 / 256 | 256 / 256 |

The two query settings use different held-out episode draws. The second cue has already been absent for 100–160 ms or 260–320 ms at query time, respectively. Either single-cue intervention yields exactly 128/256 by design and verified inference. Average firing measured on the 320 ms tests: frozen 7.2–9.0 Hz per neuron, joint 16.6–22.6 Hz. Nearly all recurrent weights changed in the joint arm; none changed in the frozen arm. These are supervised synthetic screening results, not evidence of an advantage from spherical topology, low power, or counterfactual information from the robot. A fixed set of 8 spatial neighbors is used here, not a hexagonal or dynamically directional graph.
