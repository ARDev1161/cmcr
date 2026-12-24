# CMCR research guide

**Continuous Multimodal Cognitive Reservoir** explores one question through a small robot. Can the robot follow a goal after the cue disappears, even while its language model is offline?

![Tetrahedral placement of the four ports](images/sphere.svg)

A camera shows a target. The robot turns a corner and loses sight of it. The recurrent state must carry enough information to choose the correct branch. If a passage is blocked, the controller can ask for guidance while it continues to balance and react locally.

## Start here

1. [Functional architecture](functional_architecture.md) explains the single shell and the contact-depth hypothesis.
2. [Interfaces](interfaces.md) follows one goal from the dialogue port to the body and back.
3. [Evidence](evidence.md) separates measurements from proposed capabilities.
4. [Roadmap](development_roadmap.md) defines tests that can change the design.

[Краткое описание проекта на русском](overview_ru.md)

## Scope

M0 is the original synthetic surface experiment. The thick wall, robot tasks and asynchronous dialogue extend that research plan. The first pilot tests connectivity only. No trained robot, five-minute recall or working VLM integration is claimed.

```{toctree}
:hidden:
:caption: Design and evaluation

overview_ru
functional_architecture
interfaces
development_roadmap
evidence
```

```{toctree}
:hidden:
:caption: Original M0 and maintenance

literature
m0-design
m0-experiments
site_build
```
