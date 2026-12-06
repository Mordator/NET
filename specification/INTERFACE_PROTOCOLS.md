# MK-1 Hardware Interface & Swarm Communication Protocols

To maximize system resilience, the MK-1 platform completely segregates mechanical, electrical, and data domains across its docking structures.

## 1. The Dry-Dock Mechanical Interface
*   **Rule:** Mechanical latching interfaces contain **zero electrical pins, zero liquid lines, and zero high-current connectors**.
*   **Reasoning:** Eliminates electrical arc-burning under megawatt-level high-frequency loads and prevents vacuum diffusion welding (fusing of contacts) in deep space.
*   **Data Link:** Swarm node communication is achieved strictly via highly isolated, carbon-shielded **CAN bus** physical lines running through the mechanical latch hooks. The lines utilize optocouplers to guarantee complete galvanic isolation from the core's electromagnetic fields.

## 2. Wireless Inductive Power Bridge
*   **Mechanism:** Energy transfer between generative nodes (MSR cores) and consuming nodes (Smelter Electrodes) is achieved entirely via wireless high-frequency magnetic induction across a 5 cm vacuum gap.
*   **Thermal Management:** The 18% parasitic heat loss on the copper/aluminum receiver coils generates localized thermal loads. This heat is conducted directly into the topologically optimized structural frame, which steadily radiates it into the 2.7 K vacuum at a safe structural equilibrium temperature of +210.6°C.

## 3. Acoustic Self-Diagnostics (Acoustic Passport)
*   **Source:** The core thermoacoustic Stirling engine generates a continuous harmonic vibration at 120 Hz.
*   **Waveguide:** The integrated carbon-metal frame acts as a monolithic acoustic waveguide.
*   **Detection:** A distributed network of embedded piezoelectric sensors continuously logs the signal spectrum. Any loose mechanical joints, latch degradation, or micro-cracks immediately scatter the 120 Hz wave, generating predictable sub-harmonics (e.g., 240 Hz). The system flags the precise coordinate of the structural anomaly automatically via the CAN bus.

## 4. Adaptive LiDAR Coexistence & Optical SOS Channel (Li-Fi)
*   **Optics Protection:** To prevent the 15W high-power LiDAR emitters from blinding the sensitive CCD/CMOS matrices of adjacent Star Trackers (Astro-correctors) during close swarm operations, the emitter applies an inverse-square power throttling. Below 20 meters, power is automatically attenuated by a factor of 1000x to a safe threshold of <0.01W.
*   **Sector Masking:** The MASTER node continuously broadcasts the geometric coordinate vectors of all swarm nodes via the CAN bus. Swarm units actively cut out (mask) the laser scanning sectors that intersect with a neighbor's optical axis.
*   **Backup Optical Link:** In the event of primary RF/Radio communication failure, the LiDAR transmitter reconfigures into a high-frequency modulated laser modem (Optical Li-Fi). It transmits plain-text critical telemetry logs directly into the camera lens of the adjacent node at a 250 kHz modulation rate, ensuring absolute swarm sync under total radio blackout.
