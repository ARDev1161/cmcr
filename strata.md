# CMCR M0 — four recurrent strata

Run with NumPy and SciPy from the repository root.

    python -m experiments.strata
    python -m unittest discover -s tests -p test_strata.py

Inspired by [Moyle et al. (2021)](https://doi.org/10.1038/s41586-020-03169-5).
This is an engineering analogy. The four simultaneous 642-node spheres could
serve vision, audition, proprioception and action selection. Specialization
here consists solely of port placement. No biological weights or robot data.

All cases use 15,360 directed local links and 384 directed cross-shell links.
Each shell pair gets 32 reciprocal bridges. Aligned links preserve position,
distributed links use separate random endpoints per partner, and hubs reuse
32 cells per shell across all three partners. Hubs have no privileged dynamics.

The discrete update is x' = 0.6 x + 0.4 tanh(W x + cue + noise).
Signs are frozen and paired locally. Each row scales by 1.25 / sqrt(degree).
Independent Gaussian drive noise has SD 0.003. Three two-tick signed cues
arrive at ticks 0, 3, 6 with gain 0.8–1.2. A separate linear ridge decoder
at each read time sees seven cells on shell four. Each seed uses 128 train
and 128 test trials with fresh noise and gain, sharing all eight sign patterns.

| Wiring | Mean minimum hops to output | Bit accuracy t=11 | t=23 |
|---|---:|---:|---:|
| aligned | 12.67 | 49.9% | 49.5% |
| distributed | 6.38 | 62.8% | 85.4% |
| hubs | 5.83 | 62.3% | 81.2% |

Means over seeds 0–7 and three inputs. Chance 50%. The script also reports
per-source means and population standard deviations across seeds.
This small screen cannot establish a reliable ranking of the two random
schemes. Later accuracy includes propagation time and does not isolate
memory lifetime. Compare against the LIF model before choosing a default.
