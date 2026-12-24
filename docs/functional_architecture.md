# Functional architecture

## One wall, four patches

![Tetrahedral arrangement, viewed along the dialogue port](images/sphere.svg)

Place the patch centres at (1,1,1), (1,−1,−1), (−1,1,−1) and (−1,−1,1), each divided by √3. The pairwise dot product is −1/3, giving 109.47° separation. A view down D projects the other three patches from the far side. The dashed tetrahedron is a placement guide.

Keep the original [M0 surface](m0-design.md) as a comparator. For the proposed wall, sample concentric meshes and connect adjacent depths. Update every cell from the previous tick. A depth index describes location, never a sequential processing stage. The same cell can carry information from several ports.

| Design choice | First implementation | Check before scaling |
| --- | --- | --- |
| Surface | Triangulated icosphere, mostly six neighbours | Record degree defects and port overlap |
| Depth | Connect nearby points across adjacent meshes in both directions | Measure radial versus lateral propagation |
| Density | Equal vertex counts as a simple control | Compare with fewer vertices at smaller radii |
| Long links | Reallocate a fixed edge budget to distant partners | Compare local, distributed and shared endpoints |
| Time | Mix fast and slow cells within each neighbourhood | Shuffle time constants and compare with one tuned value |

## Can a rich input survive local mixing?

![Wall cross section, with lateral spread and a depth axis](images/section.svg)

A 20 × 20 array contains 400 scalars. A circular patch 20 pitches across on a square grid has roughly 314 sites. A scalar per site would already discard degrees of freedom. In the lossless-input control, select the nearest 400 distinct sites and record the measured diameter. For a fixed diameter use enough channels per site or report the compression separately. Test the codec before coupling cells.

With equal radial and lateral propagation speed, the time to cross a patch radius also reaches depth H ≈ D/2. This is a candidate scale. On a curved discrete mesh count distances in the same physical units and report actual layer spacing. A wider footprint can still carry a blurred signal.

## Dynamics and attention

At each tick, combine sparse recurrent input, fresh encoded samples and an optional goal bias. Apply a bounded nonlinearity and mix it with the previous state using a leak determined by the cell time constant. Silence advances the state. A deliberate episode reset clears it.

Compare three ways for D to influence that update. Inject a goal vector, add bounded multiplicative gain, or combine the two. Expire each modulation with its goal. Hold recurrent weights fixed during the comparison. Test whether gains help recover task-relevant signals and whether unrelated cues disappear.

The [nerve-ring study](https://doi.org/10.1038/s41586-020-03169-5) motivates testing bridge cells. [Thalamocortical pathways](https://pmc.ncbi.nlm.nih.gov/articles/PMC6733550/) motivate testing selective communication. Neither source specifies the robot geometry or predicts its performance.

## Scaling estimate

32 meshes × 10,242 cells = 327,744 states. At 16 incoming edges per cell there are 5,243,904 directed weights. FP16 weights take about 10 MiB and 32-bit source indices another 20 MiB. Row offsets, training history, gradients, optimizer state and codecs are extra. Profile the real tick latency before scaling.
