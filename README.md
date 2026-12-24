# Continuous Multimodal Cognitive Reservoir (CMCR)

Can a small recurrent controller remember a cue, coordinate a body and decide when to ask a larger model for help? CMCR tests this question with one continuously evolving state, four spatial interfaces and an optional language or vision-language model.

![One spherical medium with four contact patches](docs/images/sphere.svg)

**Documentation branch · research design · 24 December 2026.** Start with the [illustrated guide](docs/index.md) or [обзор на русском](docs/overview_ru.md). This branch contains design documents and the site build. Experimental code lives on [separate branches](docs/evidence.md).

| Reader question | Guide |
| --- | --- |
| Why a thick spherical wall? | [Functional architecture](docs/functional_architecture.md) |
| What crosses each interface? | [Robot and dialogue contracts](docs/interfaces.md) |
| What should we build first? | [Roadmap and decisions](docs/development_roadmap.md) |
| What evidence exists? | [Pilot results and limitations](docs/evidence.md) |
| How do I run the site? | [Local build and CI](docs/site_build.md) |

## Original M0 research question

Can heterogeneous time constants and spatially distributed ports improve delayed recall and cross-modal association against comparable recurrent controls? Start with 4,096–16,384 simulated nodes and synthetic streams. Continuous activity alone establishes neither memory nor consciousness.

- [Literature review](docs/literature.md)
- [M0 surface model](docs/m0-design.md)
- [Experimental protocol and acceptance criteria](docs/m0-experiments.md)
