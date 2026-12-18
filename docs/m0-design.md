# M0 — Digital dynamical sphere

Status: proposed engineering design, not an implemented system. Reconstructed milestone: sparse PyTorch recurrent medium, 4,096–16,384 nodes, heterogeneous time constants; characterize decay, resonance, attractors, stability and information retention; compare ESN, LSTM and Transformer. Remaining numerical defaults and model details below are proposals.

## 1. Scope and operational definitions

The medium has state x(t), advances at a fixed simulation clock even when no new input arrives, and is never reset simply because a sensor is silent or a text turn ends. A reset is explicit between independent experimental episodes only. Physical continuous time is represented by finite discrete steps; real-time execution and meaningful persistence must be measured separately.

The eventual concept uses four modality-specific encoders (vision, audio, proprioception, text) connected to a common medium and four readouts (display, speakers, robot actuators, chat). M0 uses synthetic vector sources and supervised diagnostic readouts instead of neural encoders, LLMs, physical actuators or autonomous behavior. Text may later use an external language module rather than replace the medium.

```mermaid
flowchart LR
  V[Vision stream] --> P[Timestamped input ports]
  A[Audio stream] --> P
  S[Proprioceptive stream] --> P
  T[Text-like events] --> P
  P --> R[Shared spherical reservoir]
  R --> R
  C[Simulation clock] --> R
  R --> O[Diagnostic readouts]
  R --> M[State traces and metrics]
```

No hidden history buffer or task label is allowed beyond the documented input hold and the recurrent state. Baselines can use their explicitly declared causal context mechanisms.

## 2. M0-A: first-order nonlinear graph

Use a deterministic near-uniform Fibonacci point set p_i on the unit sphere S² (surface, not filled volume); each node holds one scalar x_i. Use a spatial nearest-neighbor graph with k directed incoming edges, no self-edges, plus an explicitly controlled fraction of long-range edges.

Geodesic distance d_ij = acos(clamp(p_i · p_j, -1, 1)). Proposed raw weight distribution: seeded signed random values with a distance envelope for local edges, then global gain normalization; log actual degree, distance, and weight distributions. Keep the local versus long-range fraction explicit. Define W_ij as the influence of j on i.

Continuous model (dimensionless x, physical time in seconds):

```text
tau_i * dx_i/dt = -x_i + tanh(g * sum_j W_ij x_j + sum_m B_m u_m(t) + b_i)
```

Numerical update: freeze forcing across one step (exponential Euler for leak):

```text
alpha_i = 1 - exp(-dt / tau_i)
x_next = (1-alpha) * x + alpha * tanh(g * W @ x + B @ u + b)
```

With tau_i > 0 and bounded initial x in [-1,1], the update is a convex combination of bounded values, so state amplitude remains bounded; this is not a guarantee of fading memory or unique attractors. Bias starts at zero. Normalize W to measured spectral radius 1 for gain sweeps when feasible; record estimation method and residual and also report an induced-norm bound. For a conservative contracting regime we can instead enforce |g|*||W||_infinity < 1. Gain near or above 1 is exploratory; require finite perturbation and same-input convergence tests, not merely a spectral-radius threshold.

### Initial configuration (proposed, subject to review)

| Parameter | Default / sweep |
|---|---|
| N | 4,096 baseline; 8,192, 16,384 scale checks; 64–256 CI smoke |
| k incoming | 24 baseline; 8, 16, 32 sensitivity |
| Long-range fraction | 0, 0.05, 0.15 of incoming edges, replaced not appended |
| Clock dt | 0.01 s; half-step convergence test |
| Tau | log-uniform 0.02–10 s; homogeneous controls including tuned single tau |
| g | 0, 0.25, 0.5, 0.8, 0.95, 1.05, 1.2 after radius normalization |
| Activation | tanh; identity only in a verified stable linear analytic control |
| Input embedding | 16 standardized synthetic scalars per modality |
| Port | four separated geodesic patches, equal node count (initially 5% each), fixed seeded sparse input maps, normalized RMS injection per modality and matched in controls |
| Numeric type | float32 routine; float64 small reference and convergence |
| Device | CPU reference and CUDA on available GPU |
| Readouts | ridge regression or logistic/linear classifiers, fit on training split only |

Time constants initially independent of positions; spatially clustered tau is a separate ablation. Recurrent weights and input projections fixed throughout M0-A. Gain, topology, and tau tuned on validation only.

Port patches should be configurable and reproducible, e.g. tetrahedrally separated centers; control random versus localized input, identical total active nodes and injection strength. No physical conduction or finite propagation speed is implied: multi-hop dependencies are a graph effect, measured rather than asserted.

## 3. Stream contract

One logical tick at dt = 10 ms. Each source emits timestamped vectors independently (example nominal rates: vision 30 Hz, audio features 50 Hz, proprioception 100 Hz, text sparse irregular events ~2 Hz). Generate integer tick assignments or quantize to the first tick at/after event time; never consume future events. Record sequence number, original timestamp, ingestion tick, validity and source ID. Explicitly define behavior for multiple events within a tick (last event for held features, sum or ordered aggregation for pulse events).

For ordinary sensor demonstrations use causal sample-and-hold, age and validity with fixed per-source expiry. Missing/expired sensor means zero injection and valid=false; an inactive stream advances the clock. For memory/gap tests use one-tick impulses or explicitly cleared samples so the ingress buffer cannot itself retain targets. Masks/ages are logged; if exposed as input they must be identical in all trained baselines and may not encode target labels.

## 4. Optional M0-B: genuine wave-like dynamics

The first-order graph is deliberately simple. If resonance/propagation is absent or too weak, compare a separate graph-based damped oscillator medium, inspired by wave and neural-field research:

```text
dq/dt = v
dv/dt = -2*gamma*v - omega0^2*q - c^2*L*q - beta*q^3 + B*u
```

L is a positive semidefinite symmetric graph Laplacian; gamma > 0, omega0 >= 0, beta >= 0 initially. q and v are the dynamical state. Use a stable integrator with convergence checks and step size chosen using the graph spectrum; log energy, damped oscillations and propagation. Passive dynamics decay; test gain/active coupling only as a separately specified experiment. Compare at equal scalar state dimension (e.g. N nodes in A versus N/2 positions with q,v in B) and also report equal-site scaling separately.

This is not an electromagnetic or circuit simulator. Electrical implementation would need boundary conditions, an actual material/device model, driving power, nonlinearities, sensing and measurement. Do not interpret an arbitrary signed W as material conductance.

## 5. Planned repository / APIs

```text
src/cmcr/
  topology.py    # sphere, rewired, random, torus
  reservoir.py   # stateful step and reset
  streams.py     # deterministic asynchronous generator and ingress
  readout.py     # train-only fit, frozen evaluation
  metrics.py     # mathematical and task diagnostics
  baselines.py   # simple filters, ESN; LSTM/Transformer evaluation
  cli.py         # simulate, benchmark, report
configs/
tests/
experiments/
```

Proposed contracts (not yet implemented):

- Topology consists of positions, directed edge indices, sparse weights, topology seed/metadata. No N×N dense allocation on the large-model execution path; use CPU spatial search for graph generation and sparse/gather-based batched operations.
- Reservoir: reset(seed or provided initial state), step(input, dt), state() snapshot. Persist simulator state separately from model configuration, including time index and ingress state for exact same-device resume.
- Readout: fit(train_states, train_targets), predict(states); no access to raw history unless baseline definition explicitly permits it.
- Runner: deterministic simulation clock decoupled from wall-clock, seed/config/dependency versions, per-run metrics and trace samples. CLI interface and formats defined by the implementation, but never require GUI.
- Visualization: spherical state heatmap, trajectories, spatial impulse spread, spectrum, memory-vs-delay and baseline curves. Visual activity is diagnostic only.

## 6. Compute and implementation plan

At N=16,384 and k=24 there are 393,216 directed edges. A float32 value vector plus int64 column indices is roughly 4.5 MiB, excluding row offsets, buffers, input/readout maps and backend overhead; the state vector is 64 KiB per sample. Training state traces dominate memory (e.g. 100,000 full float32 snapshots at N=16,384 are about 6.1 GiB). Stream/chunk traces, preselect diagnostic probes, and avoid full dense Gram allocation when fitting long traces without considering memory and conditioning. CPU reference and local GPU (RTX 5060 Ti 16 GiB) are targets, not a throughput guarantee. Measure actual tick latency, utilization and peak memory; check real-time at 100 Hz on target hardware separately.

1. Package + minimal sparse stepping, deterministic topology generation, CPU CI.
2. Analytic/no-recurrence, boundedness, indexing, causal timestamp tests.
3. Perturbation and memory harness with paired random ESN and geometric controls.
4. Synthetic four-stream tasks, ablations and benchmarks.
5. Local CUDA scaling and optional alternate wave model.
6. Publish raw configuration, aggregate results, uncertainties and negative findings.

Do not add real sensors, language models, adaptive recurrent learning, hardware fabrication, or action feedback until M0 evidence is reviewed.
