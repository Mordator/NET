# TUG-BOT MK-1

An open-source concept for modular, decentralized orbital infrastructure based on autonomous robotic tugs.

**Languages:** English | [Українська](README.uk.md) | [Русский](README.ru.md)

## Project overview

The project explores a modular orbital swarm system. Architecture notes, mission concepts, and prototype code are available in [`specification/`](specification/).

## Current research topics

1. Thermal validation of the 53 cm cube frame.
2. Simulation of lunar cargo-launch concepts.
3. Frame Passport Memory, acoustic reference, and modular servicing.
4. Swarm exchange protocol and predictive position screening.
5. Preliminary LEO environmental envelope for altitude, thermal, geomagnetic, and solar conditions ([specification](specification/ENVIRONMENTAL_OPERATING_ENVELOPE.md)).

## Predictive position screening

The informal term “hallucination” describes an internal estimate of a neighboring bot's future position. The proposed use is to screen obvious safe cases before running a more detailed collision check. This is a design direction, not implemented collision-avoidance behavior; neither safety nor CPU savings have been demonstrated. See [`specification/04_predictive_coding.md`](specification/04_predictive_coding.md).

## Academic foundations and theoretical background

The following works are theoretical or historical context, not evidence that the current code implements or validates those theories. Current predictive-filter examples use thresholded residuals and simple state updates.

- **Hermann von Helmholtz** — Historical context for unconscious inference. A precise primary-source citation is not established here.
- **Rajesh P. N. Rao and Dana H. Ballard** — “Predictive coding in the visual cortex: a functional interpretation of some extra-classical receptive-field effects,” *Nature Neuroscience* 2, 79–87 (1999). [DOI](https://doi.org/10.1038/4580).
- **Anil Seth** — *Being You: A New Science of Consciousness* (2021), contextual reading on perception and consciousness. [Author's book page](https://www.anilseth.com/being-you/).
- **Geoffrey E. Hinton, Peter Dayan, Brendan J. Frey, and Radford M. Neal** — “The ‘Wake-Sleep’ Algorithm for Unsupervised Neural Networks,” *Science* 268(5214), 1158–1161 (1995). [DOI](https://doi.org/10.1126/science.7761831). This algorithm is not implemented by the current calibration-mean initialization.
- **Dano Balogh** — The exact publication intended by earlier project notes has not been identified or verified; no specific research claim is attributed.

## Related tools and concepts

- **Orbital dynamics:** [Orekit](https://www.orekit.org/) and [Astropy](https://www.astropy.org/) are relevant external projects; their use does not imply that this repository's simulations are validated.
- **Swarm exchange:** [`SWARM_EXCHANGE_PROTOCOL.md`](specification/SWARM_EXCHANGE_PROTOCOL.md) is a draft logical protocol. Python is intended for a future reference prototype; hardware interfaces and drivers are not implemented.
- **Gyro-free IMU:** A distributed-accelerometer approach is a candidate for evaluation; sensor geometry and a safe operating envelope have not been selected. The [Russian](specification/ENCODER_GYROSCOPE_CLASSIC_RU.svg) and [English](specification/ENCODER_GYROSCOPE_CLASSIC_EN.svg) rotor-gyro diagrams are reference concepts, not the current design. See [`ENCODER_ORIENTATION_RECOVERY_RU.md`](specification/ENCODER_ORIENTATION_RECOVERY_RU.md).
- **NASA core Flight System (cFS):** A possible reference architecture; it is not integrated into or validated for the MK-1.
- **Cantera:** A possible thermodynamic-analysis tool; no project-specific validation claim is made here.

## Documentation languages

This project overview is available in English, Ukrainian, and Russian. The technical specifications are currently maintained in a mixture of languages; not every specification has a complete translation yet. The language links above always point to the corresponding overview rather than an automatic translation.
