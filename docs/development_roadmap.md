# Development roadmap

These are proposed experiments in dependency order. Each decision has a control that could favour a simpler design.

| Stage | Deliverable | Decision |
| --- | --- | --- |
| M0 · Surface | Reproducible decay, stability, recall and association curves | Apply the [original acceptance gates](m0-experiments.md) before claiming a geometry effect |
| M1 · Wall | Depth × delay reconstruction plots and timing | Keep depth only if it improves held-out recovery at a fixed budget |
| M2 · Body | Simulated differential drive with two direct outputs | Require better delayed choices than the reset control on unseen layouts |
| M3 · Dialogue | Mock worker followed by a real VLM | Require correct cancellation, uninterrupted deadlines and measurable benefit per call |
| M4 · Gecko | Nine joint targets in simulation, then a restrained bench test | Compare transfer against training from scratch before adding complexity |
| M5 · Exploration | Find a target, investigate a detour and return to base | Measure return success on unseen layouts and test dependence on retained state |

## M1 — the next run

Generate independent patterns for a single patch, then activate all four with independent asynchronous inputs. Start with nominal diameters 10 and 20 pitches. Sweep 5, 10, 16, 20 and 32 layers where the mesh supports that thickness. Log actual patch diameter and wall thickness. Reject overlapping patches and nonpositive inner radii.

- Fit the same regularized linear probe on a fixed number of cells at each depth. Split by episode before fitting. Choose regularization on validation data.
- Measure normalized reconstruction error, effective rank, cross-port interference and the first detectable response. Align comparisons both by injection and by arrival. A late arrival alone says little about retention.
- Run a fixed-density sweep to measure growth cost and a matched-state, matched-edge sweep to isolate geometric effects. Report changed spatial resolution in the latter.
- Compare H/D near 0.5 with both thinner and thicker walls. If the optimum shifts with D, noise or seed, retain a measured trade-off curve instead of a universal ratio.

## M2 — the first body

Show a left or right cue before an occluded T-junction. Randomize cue identity, delay, textures and wheel friction. Use a matched-pose replay at the fork to remove heading and velocity as alternative memory channels. Compare intact state, state reset after the cue, shuffled cues and a parameter-matched GRU. Keep the cue out of reward inputs at evaluation.

Report balanced choice accuracy by delay, collisions per metre and paired intervals over seeds. Increase delays from seconds toward 300 seconds only after shorter delays pass. A five-minute time constant is insufficient evidence of five-minute recall.

## M3–M5 — testing autonomy

Inject delayed, duplicate and out-of-order replies, queue saturation and worker shutdown. Require zero stale commands applied in the fault suite. Track missed motor deadlines and p99 tick time alongside success. Compare always offline, periodic and learned requests under the same scenarios.

Train the gecko to stand before walking. Vary mass, contact friction, actuator lag and sensor noise. Compare a new motor codec with a fully retrained controller. Require an independently tested stop path before hardware trials.

For exploration, hide the base and vary the return route. Compare against reactive and odometry-only controls. If claiming an internal map, test unseen shortcuts and decode spatial relationships independently of return success.

## Evidence to retain

For each run archive revision, seed list, environment split, graph hash, model and codec versions, device, observation schedule, actuator logs, failure traces and raw metrics. Freeze primary metrics and practical margins before held-out runs. Record negative results in the [evidence guide](evidence.md).
