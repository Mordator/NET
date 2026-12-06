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

## 7. Silicon Thermal Insulation, Acoustic Masking & Optical CAN Bridge

To expansion-proof the design against harsh thermal, acoustic, and electromagnetic limitations, the MK-1 framework implements the following engineering modifications:

*   **Helium-Buffered Peltier Cryo-Box:** Inside the service module, sensitive silicon chips, capacitors, and battery buffers are enclosed in a hermetic box filled with gaseous Helium. The helium matrix acts as an acoustic vibration dampener (filtering 85% of structural noise) and functions as a high-conduction thermal media. Six Peltier zones encasing the box pump out a total of 70W of cumulative internal and radiative heat loads, maintaining a steady +30°C silicon core comfort zone while powered by 466W from the main MSR electrical bus.
*   **Biological Acoustic Filtering (The Heart-Ear Principle):** The onboard diagnostic AI implements structural noise-masking. The continuous 120 Hz vibration of the thermoacoustic Stirling engine is mathematically designated as the baseline zero vector. The piezoelectric network filters out this signature frequency, leaving the sensors highly responsive only to foreign sub-harmonics and crack-propagation frequencies.
*   **Carbon DLC Emitter Cones & Optical CAN (Li-Fi):** Docking interface cones are coated with Diamond-Like Carbon (DLC) layers, serving as a dry, non-fusing anti-weld barrier against vacuum cold-welding. The carbon matrix operates as a high-resistance discharge pathway, safe-bleeding static potential differences during node-mating. Physical copper CAN bus connections are replaced by solid-state Infrared Optical Transceivers (Li-Fi embedded inside the mechanical latch cavities), preventing high-voltage inductive noise from corrupting data streams during smelter operations.

*   **Radiation-Hardened Metal-Clad Fiber Optic Backbone (MHD Storm Remedy):** To completely mitigate copper-wire inductive voltage blinding during high-power 150 kHz smelter operations, all internal and inter-node data routing is upgraded to a fiber-optic architecture. The backbone utilizes Pure Silica Core (hydroxyl-free) glass filaments encased in a protective aluminum-gold metallic cladding, capable of operating from -269°C up to +400°C. 
*   **Thermal Annealing & Expanded Beam Interfaces:** Cumulative radiation-induced glass browning caused by the MSR neutron flux is continuously self-healed via passive thermal annealing driven by the frame’s steady +200°C operational environment. Inter-node optical alignments across the dry mechanical docks utilize hermetic Expanded Beam (lens-based) connector interfaces, expanding the microscopic fiber light path into a 1.5 mm expanded beam that easily bypasses vacuum space-dust occlusion, guaranteeing 100% EMI-immune data-bus sync.

*   **Sector Masking:** The MASTER node continuously broadcasts the geometric coordinate vectors of all swarm nodes via the CAN bus. Swarm units actively cut out (mask) the laser scanning sectors that intersect with a neighbor's optical axis.
*   **Backup Optical Link:** In the event of primary RF/Radio communication failure, the LiDAR transmitter reconfigures into a high-frequency modulated laser modem (Optical Li-Fi). It transmits plain-text critical telemetry logs directly into the camera lens of the adjacent node at a 250 kHz modulation rate, ensuring absolute swarm sync under total radio blackout.

*   **Hermetic Glass-to-Metal Seal (GTMS) & Aluminum-Clad Armor:** To prevent Helium buffer depressurization from the avionics cryo-box into the deep space vacuum, the fiber optic backbone is factory-armored within a continuous, co-extruded Aluminum conduit (corrugated metal cladding). At the entry interface of the titanium cryo-box, the metal armor is laser-stripped, and the bare silica core is fused inside a high-density borosilicate glass sleeve, forming a monolithic, molecular-level **Glass-to-Metal Seal (GTMS)**. This configuration eliminates polymer degradation, dampens shearing loads, and mathematically limits helium diffusion losses to less than $10^{-9} \text{ grams}$ over a 30-year operational lifecycle.

*   **Rigid Conduit Integration & Threaded Fastener Interface:** The aluminum-clad fiber optic strand is routed internally within the hollow, topologically optimized structural frame members for ultimate cosmic-ray shielding. At the intersection boundary with the avionics cryo-box, the conduit terminates in a heavy-duty rigid Titanium (Ti-6Al-4V) threaded sleeve/union joint. This rigid coupler forces a zero-bend straight alignment directly into the monolithic Glass-to-Metal Seal (GTMS). Soft Indium crush-washers are compressed within the threaded interface assembly, ensuring a absolute vacuum-tight seal that isolates the differential thermal stress ($\Delta T = 170^\circ\text{C}$) and retains the internal helium gas without thread deformation.
