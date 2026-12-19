# Continuous Multimodal Cognitive Reservoir (CMCR)

CMCR is an exploratory research project investigating a continuously evolving, spatially structured dynamical medium as a common state substrate for multimodal robotic cognition.

## Research question

Can a recurrent medium on a sphere, with heterogeneous intrinsic timescales and spatially distributed input/output ports, preserve and integrate useful information across asynchronous sensory streams better than comparable non-spatial recurrent models?

Continuous evolution is an engineering property, not evidence of consciousness, agency, or indefinite memory. The sphere is a hypothesis to be tested, not a prerequisite for useful cognition.

## Milestone M0 — digital dynamical sphere

- Simulate a sparse recurrent medium of 4,096–16,384 nodes in PyTorch.
- Characterize decay, perturbation response, resonance, stability, possible attractors, and information retention.
- Compare with random ESNs, topology/timescale ablations, multimodal LSTM and causal Transformer baselines.
- Start with synthetic asynchronous vision, audio, proprioception and text-like streams; no pretrained models, hardware or robot control in M0.

## Documents

- [Literature review and positioning](docs/literature.md)
- [M0 architecture and interfaces](docs/m0-design.md)
- [M0 experimental protocol and acceptance criteria](docs/m0-experiments.md)

Status: **CPU core preview**, 2026-12-19. No comparative task results yet. The initial design reconstructs the previous M0 specification from available discussion; proposed engineering defaults and thresholds remain reviewable.

The isolated CPU preview is described in [M0-A core and smoke commands](docs/m0-core-preview.md). It implements the fixed-clock recurrent kernel and local spherical graph, not the experimental comparator matrix.

See the [3D architecture and candidate port layouts](docs/cmcr-architecture-3d.md).
