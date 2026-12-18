# CMCR literature review — M0

Date: 2026-12-18. Scope: initial targeted review of research directly relevant to the M0 hypothesis; not a systematic review or an exhaustive novelty search. Findings below are based on publications, abstracts and accessible supporting texts, not a reproduction of their experiments.

## Closest prior work

| Source | Established idea | Consequence for CMCR |
|---|---|---|
| Jaeger (2001), corrected report (2010), [Echo State approach](https://www.ai.rug.nl/minds/uploads/EchoStatesTechRepErratum.pdf), GMD Report 148 | Fixed recurrent dynamics with learned readouts and fading influence of initial conditions | Random leaky ESN is the mandatory reference model; first use frozen recurrent weights. |
| Maass, Natschläger & Markram (2002), [Real-time computing without stable states](https://doi.org/10.1162/089976602760407955) | Continuous multimodal, input-driven transient computation using a recurrent circuit and trainable readouts | Continuous multimodal reservoirs are not a novel claim. Investigate the specific medium and measurable memory rather than simply its existence. |
| Amari (1977), [Dynamics of pattern formation in lateral-inhibition type neural fields](https://doi.org/10.1007/BF00337259) | Spatial excitation/inhibition can produce localized persistent patterns and transitions | Treat signed local coupling, persistent patterns and prompt-induced state changes as hypotheses, not guarantees. |
| Dambre et al. (2012), [Information processing capacity of dynamical systems](https://doi.org/10.1038/srep00514) | Measures linear and nonlinear functions of past inputs recoverable from dynamical states; total capacity is bounded by the number of independent state variables under stated conditions | Quantify delayed reconstruction and nonlinear memory using held-out data; never equate activity with useful memory. |
| Yildiz, Jaeger & Kiebel (2012), [Re-visiting the echo state property](https://doi.org/10.1016/j.neunet.2012.07.005) | Spectral radius below unity alone is not a sufficient ESP criterion | Inspect convergence from different initial conditions, finite perturbation growth and input-dependent stability. |
| Visser, Nicks, Faugeras & Coombes (2017), [Standing and travelling waves in a spherical brain model](https://doi.org/10.1016/j.physd.2017.02.017) | Delayed neural fields on a sphere exhibit standing/travelling wave solutions in particular regimes | Direct prior art for the sphere. Use geodesic distance, consider delays and measure actual propagation; do not assume spherical geometry itself is new. |
| Bressloff (2019), [Stochastic neural field theory of wandering bumps on a sphere](https://doi.org/10.1016/j.physd.2019.04.010) | Spherical localized solutions may drift under noise; symmetry matters | Test whether remembered patterns are cue-specific and noise-stable, not just long-lived. |
| Tanaka et al. (2019), [Recent advances in physical reservoir computing](https://doi.org/10.1016/j.neunet.2019.03.005) | Survey of physical dynamical substrates with trained readouts | A future physical implementation is plausible as a research direction; digital M0 is not evidence for a working physical device. |
| Hughes et al. (2019), [Wave physics as an analog recurrent neural network](https://doi.org/10.1126/sciadv.aay6946) | Wave propagation can implement temporal recurrent processing | Keep an optional damped-wave graph model distinct from the first-order recurrent model. |
| Dale et al. (2021), [Reservoir computing quality: connectivity and topology](https://doi.org/10.1007/s11047-020-09823-1) | Structural properties of the reservoir can affect dynamics and computational quality; advantages are not universal | Match state/edge budgets and compare with degree-preserving rewiring and a boundaryless non-spherical spatial control. |
| Tanaka et al. (2022), [Reservoir computing with diverse timescales for prediction of multiscale dynamics](https://doi.org/10.1103/PhysRevResearch.4.L032014) | Heterogeneous leaky-integrator neurons improved particular multiscale prediction tasks | Factorial ablation of heterogeneous versus homogeneous time constants; evaluate several physical-time delays. |
| [Association between different sensory modalities based on concurrent time series data obtained by a collaborative reservoir computing model](https://doi.org/10.1038/s41598-023-27385-x) (2023) | Interacting reservoir modules associate multiple sensory streams | Compare shared medium with isolated per-modality reservoirs and late fusion; assess missing-stream robustness. |
| Kong, Brewer & Lai (2024), [Reservoir-computing based associative memory and itinerancy for complex dynamical attractors](https://doi.org/10.1038/s41467-024-49190-4) | Trained reservoir models can retrieve and switch among complex dynamics | Keep persistent associative memory distinct from ordinary fading memory; use cue and recovery tests. |

## Synthesis and research positioning

CMCR combines four established ideas: fixed/transient recurrent computation, spatial neural fields, heterogeneous timescales, and continuous multimodal fusion. The literature already includes spherical field models and multimodal reservoirs individually, so neither geometry nor modality integration alone establishes novelty.

M0 asks a narrower, falsifiable question: at equal observed state dimension and recurrent connection budget, do a sphere and spatially separated input ports offer better delay-dependent information retention and asynchronous cross-modal association than controls, accounting for the effect of heterogeneous time constants?

A negative answer is useful: it would justify using a simpler reservoir rather than imposing the original geometry. Positive results need replication across seeds and tasks and do not imply superiority over all recurrent or attention-based algorithms.

## What is not established

- Persistent nonzero or oscillatory activity is not necessarily recoverable memory.
- A passive dissipative conductive sphere cannot sustain arbitrary information indefinitely without an energy source or active mechanism. A first-order signed graph is an abstract medium, not an electrical field simulation.
- Standard fading-memory dynamics and multistable associative memory are different regimes; do not require the same system to satisfy mutually contradictory convergence and persistence criteria.
- A continuously running state does not establish consciousness, self-awareness, motivation, or autonomous cognition.
- Full-text comparative review, additional recent literature, and formal novelty/patent search remain open.

## Search record

Targeted queries: echo state networks and echo state property; liquid state machines; multimodal reservoir association; heterogeneous leaky integrators; reservoir topology/connectivity; physical reservoir computing and wave computing; neural fields with spherical topology, travelling waves and stochastic bumps; associative memories of dynamical attractors. Primary papers and technical reports preferred over secondary explanations. Links above are stable publication identifiers where available.
