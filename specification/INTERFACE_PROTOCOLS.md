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

## 5. Multi-Tiered Autonomous Navigation Array (Beyond LiDAR/Astro)
To operate reliably within radar-shadowed debris sectors and intense electromagnetic fields of the inductive smelter, the MK-1 platform utilizes a three-tiered redundant navigation architecture:
*   **Inertial Tier (SINS):** A Strapdown Inertial Navigation System based on Quartz/Fiber-Optic Gyroscopes and solid-state MEMS accelerometers. It computes orientation and delta-V during optical occlusion. SINS drift errors are automatically calibrated to zero upon every successful Star Tracker (Astro-corrector) polling event.
*   **Network Tier (UWB Triangulation):** Nodes exchange phase-modulated Ultra-Wideband (UWB) radio-frequency signals via structural frame antennas. This creates a real-time, peer-to-peer positioning grid across the entire swarm, allowing coordinate tracking with millimeter precision independently of external infrastructure.
*   **Kinematic Tier (Piezoelectric Vectoring):** Embedded structural sensors map stress-wave propagation profiles from thruster firings. The onboard computer continuously estimates the shift in the center of mass and the real thrust vector, adaptively updating the positioning log based on internal physical loads.

## 6. Swarm Peer-to-Peer Localization & SAS Emergency Tracking
To eliminate dependency on rigid external navigation platforms, the MK-1 swarm utilizes a cooperative "Las Vegas / Dallas" ad-hoc tracking protocol:
*   **Virtual Individual Markers:** Every node is assigned a unique hardware cryptographic ID and a distinct infrared optical blinking pattern (ID marker). 
*   **"Dallas" Radio Frequency beacons:** Nodes continuously emit low-power RF pulses. By measuring the Doppler frequency shift across 2-3 receiving neighbor nodes, the swarm instantaneously computes the exact cross-velocities and acceleration vectors of individual units without centralized radar inputs.
*   **"Las Vegas" Optical Tracking:** Sub-arrays of nodes use wide-angle relative cameras to cross-reference the optical ID flashes of neighboring bots. If a node suffers a sensor occlusion inside a dense debris cloud, the surrounding swarm intersects their line-of-sight vectors to compute and upload the blinded node's relative coordinates via the CAN bus.
*   **SAS Protocol Integration:** If a node exhibits anomalous trajectory drift (kinetic impact, orientation loss), the SAS (Space Abort/Safety) protocol locks the adjacent nodes onto its passive markers, maintaining continuous ballistic state estimation to coordinate automated recovery or collision avoidance maneuvers.

*   **Sector Masking:** The MASTER node continuously broadcasts the geometric coordinate vectors of all swarm nodes via the CAN bus. Swarm units actively cut out (mask) the laser scanning sectors that intersect with a neighbor's optical axis.
*   **Backup Optical Link:** In the event of primary RF/Radio communication failure, the LiDAR transmitter reconfigures into a high-frequency modulated laser modem (Optical Li-Fi). It transmits plain-text critical telemetry logs directly into the camera lens of the adjacent node at a 250 kHz modulation rate, ensuring absolute swarm sync under total radio blackout.
