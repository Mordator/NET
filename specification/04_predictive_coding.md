# Architectural Specification Addendum 04: Predictive-filter concept

## Status and scope

This addendum records theoretical inspiration and a possible research direction. It is not a validated flight-software specification. The concepts and citations below do not imply that the current code implements the cited theories, has been integrated with sensors, or has been validated on hardware.

## What the current code does

- `HelmholtzRaoFilter` copies its stored state as the prediction, subtracts that from the incoming vector, and computes an unweighted Euclidean norm. If the norm exceeds the configured threshold, it adds `learning_rate * error` to the state; otherwise it increments a counter named `cpu_saved_cycles`. No heavier computation is run by either branch, and the counter is not a measurement of CPU cycles or energy.
- `SwarmCognitiveNodeMK1` applies a simple fixed prediction rule, computes an unweighted Euclidean norm over the complete residual vector, and compares it with a fixed threshold. It updates its internal vector and counters and can construct a telemetry-shaped dictionary. It does not implement a hierarchical generative model, a network transport, or consensus. Its vector combines quantities whose units and scales are not defined here.
- `AdvancedCognitiveEngineMK1.cold_start_wake_sleep` initializes a vector with the component-wise arithmetic mean of calibration data. This is not Wake-Sleep training. The acoustic routine applies a fixed heuristic to a selected sensor value; the time routine selects a serial number from the supplied peer list. Neither routine establishes a validated sensor model or a decentralized consensus protocol.

The implementations are separate examples with different update rules and thresholds. Their thresholds and counters must not be interpreted as comparable physical or computational measurements.

## Theoretical inspiration and non-goals of this implementation

Predictive inference, predictive coding, interoceptive inference, and the Helmholtz Machine/Wake-Sleep algorithm are relevant theoretical inspirations. The code described above does **not** implement hierarchical predictive coding or a Helmholtz Machine, optimize a free-energy objective, perform Wake-Sleep learning, provide decentralized consensus, or demonstrate CPU/energy savings.

The simple residual `raw - prediction` is an implementation detail, not evidence that the broader theory has been implemented. No probabilistic noise model, precision weighting, hierarchy, or principled treatment of mixed-unit vector components is currently specified.

## Proposed neighbor-position prefilter (not implemented)

For collision screening, the intended informal "hallucination" is a predicted state, not an unconstrained imagined scenario: estimate a neighboring bot's position at the time our maneuver is assessed, then compare it with our own predicted position. This is a candidate low-cost prefilter: run detailed collision analysis only for cases that may be close.

This approach need not calculate an exact closest-approach point for every neighbor. However, a difference in speed alone does not establish safety, and one predicted position cannot rule out an encounter during a maneuver interval. A safe early-out requires both positions to use the same coordinate frame and time, an explicit clearance criterion that accounts for prediction uncertainty, and a defined prediction horizon. If those conditions are not met, the prefilter must not label the case safe; it should use a more detailed check or another conservative policy.

This is a proposed design direction, not behavior of the current code. The current examples do not predict neighboring-bot positions, gate a collision-analysis routine, or measure CPU savings.

## References and attribution status

- Rao, R. P. N. & Ballard, D. H. “Predictive coding in the visual cortex: a functional interpretation of some extra-classical receptive-field effects.” *Nature Neuroscience* 2, 79–87 (1999). [doi:10.1038/4580](https://doi.org/10.1038/4580).
- Hinton, G. E., Dayan, P., Frey, B. J. & Neal, R. M. “The ‘Wake-Sleep’ Algorithm for Unsupervised Neural Networks.” *Science* 268(5214), 1158–1161 (1995). [doi:10.1126/science.7761831](https://doi.org/10.1126/science.7761831).
- Seth, A. *Being You: A New Science of Consciousness* (2021). [Author's book page](https://www.anilseth.com/being-you/). This is contextual reading, not a source for the code's behavior.
- Helmholtz's work on unconscious inference is historical context; a precise primary-source bibliographic entry is not established in this addendum.
- The exact publication by Dano Balogh intended by earlier project notes has not been identified or verified. Do not attribute a specific swarm or collision-avoidance result to him until the full citation is supplied.

## Requirements still open for a later implementation stage

Before interpreting residuals or evaluating a predictive filter, the project must decide:

1. The physical units, representation, and scale of each vector component, and whether to compare components independently or apply an explicitly justified weighting. No normalization is assumed here.
2. The sensor-noise model and how it should affect the threshold or uncertainty estimate.
3. What work is gated by the threshold and what baseline will be compared against it.
4. A repeatable measurement method for CPU time, operation counts, and/or energy, including the workload and test environment.
5. Whether the desired future system is local filtering only, hierarchical predictive coding, Wake-Sleep training, or a separately specified swarm coordination/consensus protocol.

For the proposed neighbor-position prefilter, the project must also define the position coordinate frame and timestamps, the maneuver time/horizon, the clearance and uncertainty criteria, and the conservative behavior when neighbor data is stale, missing, or uncertain.
