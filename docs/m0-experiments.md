# M0 experimental protocol — draft

## Hypotheses

- H1 (continuity): without new input or an episode reset, the digital state evolves at every tick and retains recoverable history for nonzero delays.
- H2 (timescales): heterogeneous tau improves information retention across a predefined range of delays versus a validation-tuned homogeneous tau at equal state/edge budget.
- H3 (geometry): spherical local coupling plus spatially distributed ports improves delayed memory and/or cross-modal association versus a topology-randomized but otherwise paired reservoir; an additional periodic torus control tests whether any benefit is spherical rather than simply locality without a boundary.
- H4 (stability): useful operating regimes exist that preserve information while remaining bounded and robust to small perturbations; stable driven and candidate multistable regimes are characterized separately.
- H5 (multimodal fusion): a shared medium outperforms independent modality reservoirs with late fusion on tasks where the label depends on distinct streams at different times, when budgets and causal information access are matched.

All are hypotheses; no performance claims before running experiments.

## Comparator matrix

| ID | Architecture | Controls |
|---|---|---|
| B0 | Raw current input / last sample readout | No delayed sequence state; use as leakage sanity check |
| B1 | Independent exponential filters | Same observed scalar state count and time constants; W=0 |
| B2 | Random leaky ESN | Same N, k or edge count, input gain and output dimension |
| B3 | Degree-preserving rewired spherical graph | Preserve per-node incoming/outgoing degrees when feasible, weight multiset, ports and tau assignments; record any unmatched properties; re-normalize gain and report norms |
| B4 | Periodic 2D torus local graph | Similar degree, same state and edge count, same port size and input gain |
| B5 | Four disconnected modality reservoirs + late fusion | Total N and total edge budget matched, same readout capacity; no inter-reservoir links |
| CMCR | Sphere | Homogeneous vs heterogeneous tau; localized vs scattered ports; shortcut fractions |
| B6 | Multimodal LSTM | Learned recurrent weights, fixed causal input stream, comparable state budget and a separately reported compute/parameter-matched configuration |
| B7 | Small causal Transformer | Fixed explicit context in physical seconds; causal mask; no future information or retrieval outside allowed history; sweep window length and report memory/latency/parameter budget |

For the minimal causal topology study, first compare B1–B4 and CMCR with fixed weights and identical readout training. B6/B7 are supplementary learned systems: report accuracy, training cost, recurrent state/context size, inference cost separately; do not conflate equal state count with equal computational budget. A coordinate permutation alone is not a connectivity ablation.

## Tests

| ID | Experiment | Measurements |
|---|---|---|
| E00 | Clock advances across silence; explicit stop/resume | Tick/time continuity, no implicit resets, deterministic same-device checkpoint continuation |
| E01 | W=0, b=0, isolated pulse, then zero forcing | Match exponential decay analytic solution at sample times; fitted tau; dt convergence |
| E02 | Localized pulse at each port, then silence; sweep gain | State norm decay, recoverable input-vs-delay, spatial activation radius over time, time to reach other ports |
| E03 | Driven stability: two perturbed initial states receive identical input; silent stability separately | Normalized distance trajectories; finite-time perturbation growth; settling time; nonfinite and saturation fraction |
| E04 | Small-amplitude frequency sweep and impulse spectra | Gain and phase vs frequency, PSD with noise/null control, sustained vs transient oscillations; distinguish actual resonance from low-pass response |
| E05 | Independent random input sequences | Held-out delay-specific R² and squared correlation; linear memory capacity sum for positive delays, report horizons and noise floor; selected nonlinear orthogonal polynomial/product capacity tests |
| E06 | Different modality cues separated by variable gaps | Predict product/sign-XOR of two independently generated binary cues at query time, plus delayed reconstruction from each stream; balanced labels, nuisance distractors, both cues required |
| E07 | Dropout and arrival jitter | Task performance vs interruption duration (0–10 s), asynchronous offsets and distractor intensity, no future interpolation |
| E08 | Autonomous dynamics and possible attractors | Repeated cue/initial-condition sweeps under identical zero or fixed drive, cluster/test distinguishability, recurrence and recovery after perturbation; classify fixed point, periodic-like, or unresolved dynamics conservatively |
| E09 | Scale and real-time profile | p50/p95/p99 tick latency, sample count, peak allocated memory, CPU/CUDA results, step-rate and reproducibility |

E05 delays in ticks (dt=0.01 s): 1, 5, 10, 25, 50, 100, 200, 500, 1000 (10 ms to 10 s); add denser grid for capacity estimates and report the exact set used. E06 query timing and cue intervals randomized independently of labels, dropout scenarios and no-history baseline. Clear sample/hold buffers immediately after the cue (or use impulses) to ensure the task reads reservoir memory, not an ingress feature or last-sample buffer. For valid-memory tests, read only current state; the classifier is not a recurrent memory. For E08, persistent but input-independent noise or activity is not success; classify a remembered cue above chance after silence and recovery after a perturbation on an independent trial. Multistability is not mandatory in a fading-memory operating point.

## Data splits and reproducibility

- Predeclare seeds (initial screening seed set 0–4; confirmation set 100–109). Use paired seeds/identical synthetic stimulus episodes across models where applicable.
- Split by independent episodes or time blocks with washout, not random overlapping time samples. Freeze normalization, ridge regularization, feature selection, topology tuning, gain and all other settings using train/validation only.
- Log actual washout; for contracting configurations use an appropriate convergence-tested washout (initial conservative target 100 s for maximum tau 10 s), separately evaluate persistent regimes without forcing their memory to wash out. Do not mix transient states between train/test.
- Select one best configuration per model on validation under a documented hyperparameter/search budget, then run independent test streams and confirmation seeds. Publish per-seed results, median/mean, paired differences and bootstrap confidence intervals over independent seeds; no confidence claims based only on correlated time points.
- Use two primary metrics for topology, fixed before confirmation: mean held-out R² over the E05 listed positive delays and E06 balanced accuracy averaged over declared delay/gap schedule. Report all per-delay curves and all secondary metrics, including tradeoffs in latency, saturation and instability.
- Report null/negative findings. Do not claim a universal memory-capacity bound applies to finite-sample nonlinear data unless the theorem assumptions are verified. Do not silently discard negative held-out R², failed runs, or saturated states.

## Proposed acceptance gates (engineering targets, not observed values)

M0 ground truth:
1. Small reference tests pass: explicit time/state continuity across at least 1,000 no-new-input ticks, deterministic same-device resume within documented tolerance, correct edge direction, causality, no zero-delay label leakage.
2. Analytical E01 relative error <= 1e-4 in float64 over a well-conditioned decay interval; float32 tolerance documented separately. Compare dt and dt/2 under the same physical-time input with errors disclosed.
3. At least one validated bounded, nontrivial input-sensitive operating regime at N=4,096, with no NaN/Inf over a 10-minute simulated stream. Log actual saturation and perturbation traces; low amplitude alone is not success.
4. E05/E06 beat their appropriate no-history/chance controls on at least one nonzero-delay setting with independent test data. Failure is a valid research outcome, but does not pass the useful-memory gate.
5. Complete paired topology/timescale comparisons and metrics for held-out seeds; complete 4,096–16,384 local scale/profile tests (real-time target p95 < 10 ms/tick at N=4,096 on target device, report achieved not assumed). CI smoke tests use small N and short traces; long runs are local/opt-in.

Research gate for recommending the spherical topology: on either fixed primary metric, median paired improvement >= 0.05 absolute against the best validation-selected random/rewired control, with a multiplicity-aware confidence assessment across the two primary outcomes (e.g. paired 97.5% bootstrap intervals per outcome); no comparable degradation on the other primary metric or unacceptable latency/stability penalty. Treat this threshold as a proposed practical effect size; freeze the precise noninferiority margin and tuning budget before confirmation (initial proposal 0.02 absolute). Torus comparison determines whether the evidence favors the sphere specifically or structured locality generally. If controls match or surpass the sphere, keep the simpler model and revise H3; do not tune against test seeds.

## Artifacts expected from implementation

Each run: configuration, graph/checkpoint provenance or deterministic generator metadata, code revision, library/device versions, input schedule and summary, metric JSON/CSV, selected trace samples, runtime/memory statistics. Aggregate: memory versus delay plots, paired comparisons with intervals, impulse/phase/spectrum plots, stability maps and a short report distinguishing results from hypotheses.

No actual results yet. This is a preregistration-style draft requiring review before confirmation runs.
