# MK-1 Swarm and Equipment Exchange Protocol

## Status

**Draft proposal for the software specification.** Python is the selected language for a future reference prototype of swarm behavior. This document does not define a deployed wire protocol, choose a physical bus, or provide flight-ready actuator control. Radio, LiDAR, optical signaling, and equipment interfaces have not been identified at the hardware level.

The protocol has two separate layers:

1. **Swarm behavior:** Python code decides what information or request a node should send.
2. **Exchange and transport:** a common logical message is carried by a channel adapter. The encoding, framing, modulation, and physical interfaces remain to be selected.

The design intentionally reuses the LiDAR's directed laser and optical receiver for data exchange in a dedicated communications mode. Distance-measurement pulses are not treated as data frames unless they are deliberately modulated and framed for that mode. Hardware capability and safe operation still require verification.

## Design goals

- Give every channel the same message meaning so a receiver does not interpret radio, LiDAR, and light messages differently.
- Permit a radio link for ordinary bidirectional exchange, an optical LiDAR link where supported, and onboard lights for short, low-rate signaling.
- Represent sensor reports, node state, coordination messages, equipment requests, acknowledgements, and faults.
- Keep actuator authority local: a message from another bot is a request, never a direct electrical command.
- Make channel loss, duplicate delivery, stale messages, and equipment rejection visible to the sender and operator.

## Logical message envelope

The logical envelope is independent of its eventual wire encoding. Every message carries:

| Field | Meaning |
|---|---|
| `schema_version` | Version of this message definition. |
| `source_node` | Stable identity of the sending node. |
| `source_session` | Identifier for the sender's current boot/session, to distinguish sequence resets. |
| `sequence` | Monotonically increasing per-source message number within a session; used for duplicate and replay handling. |
| `destination` | A node identity or a defined broadcast group. |
| `message_class` | Typed category such as heartbeat, state, sensor report, frame-passport record, coordination, equipment request, acknowledgement, or fault. |
| `priority` | Scheduling class; the exact ordering and resource budget are not yet selected. |
| `payload` | Class-specific fields, with units and scale declared for numeric measurements. |

Each transport adapter adds its own framing, length, fragmentation/reassembly, integrity check, and channel metadata. Authentication and key management are required before accepting remote equipment requests, but their algorithms and provisioning are not selected here. The exact serialization format and freshness/deadline representation are also open because transport capabilities and clock synchronization are unknown.

Repeated delivery over multiple channels must be deduplicated using `(source_node, source_session, sequence)`. Relays must preserve the logical message identity; they must not silently convert a rejected or expired command into a new request.

## Channel profiles

| Channel | Intended role in this draft | Limitations and conditions |
|---|---|---|
| Radio | Primary bidirectional exchange for node state, sensor summaries, coordination, acknowledgements, and approved equipment requests. | Radio standard, addressing, range, throughput, latency, and link-loss behavior are unknown. |
| LiDAR/optical | Directed, line-of-sight bidirectional exchange using the common logical messages. | Enter a dedicated mode: align the head to the peer, stop the LiDAR scan motor and hold its direction, then modulate the laser to transmit a framed message. The peer receives and decodes it, then sends its response by the same method in a separate turn. Modulation, receiver support, scan-drive behavior, optical safety, and compatibility with ranging require hardware-specific validation. |
| Onboard lights | Short, low-rate, preferably one-way discovery, identity, or emergency-status signaling. | Not a general data channel and not a path for actuator commands. Receiver, optical coding, visibility, interference with navigation, and allowed signaling rate are unspecified. |

The radio link is the proposed default for routine exchange; this is a logical preference, not a selected radio technology. LiDAR communication is a deliberate scan-pause-and-point mode, not an assumption that ordinary ranging pulses already contain data. While the scan motor is stopped, the node must not rely on that scan for collision avoidance or other safety-critical navigation. Channel fallback and simultaneous transmission require explicit arbitration, channel-health rules, and duplicate handling before implementation.

### LiDAR directional exchange sequence

1. The initiating node tracks the peer and confirms that the optical path and pointing are suitable for communication.
2. The node requests a communications window. If local navigation or safety functions require scanning, the window is denied or deferred.
3. During an approved window, the LiDAR scan motor stops and the optical head holds its direction toward the peer.
4. The initiator modulates its laser with a framed message. The peer's optical receiver decodes and validates the message using the common envelope.
5. The peer responds in a separate transmit turn using the same procedure. This draft assumes half-duplex turn-taking; full-duplex operation is not assumed.
6. On completion, timeout, loss of pointing, or a local safety request, both nodes leave communications mode and resume their locally defined safe behavior.

The modulation format, data rate, framing details, pointing tolerance, communications-window duration, and motor stop/hold implementation remain hardware decisions. The optical transmitter must respect the hardware's power and eye-safety limits; this document assigns no laser power or timing values.

## Equipment-facing messages

The exchange layer exposes typed telemetry and **requests** through device adapters. It does not prescribe a physical equipment bus.

| Equipment | Message role | Required local behavior |
|---|---|---|
| Piezoelectric sensors | Publish samples or summaries with sensor identity, sample time, value, units, scale, calibration revision, and health/status. | Do not infer units, thresholds, or calibration from another channel. |
| Frame memory carrier | Store and return the frame passport: frame identity, manufacture/revision data, module history, verified load limits, impact/load counts, element operating hours and wear-model revision, radiation exposure, acoustic reference profile, and record integrity/version. | The carrier is physically bound to its frame and read through a service interface. Passport contents are returned only to an authorized maintenance request. |
| Maneuver-thruster valves | Receive a bounded, typed actuation request only through the local controller; return accepted/rejected status and measured state. | Local interlocks and limits remain authoritative. Reject stale, duplicate, unauthenticated, out-of-range, or unsafe requests. The request schema and safe state depend on the valve hardware and mission safety analysis. |
| Traction-engine control | Exchange status and typed setpoint requests through the engine's local control adapter. | The engine controller validates every request and retains local authority, limits, and fault response. No remote command may bypass those checks. |
| Docking nodes | Exchange identity, relative state, readiness, latch-state telemetry, and (if later approved) a docking request/acknowledgement sequence. | Physical latch actions require local interlocks and a separately verified approach/abort procedure; network connectivity alone is not authorization. |
| Optional equipment | Advertise a capability identifier and schema version; exchange only messages defined by that capability. | Unknown capabilities or message versions are rejected or safely ignored; no generic untyped actuator command is defined. |

An equipment request should be an idempotent desired-state request rather than a toggle. It must carry an operation identifier and a bounded validity period once a clock/freshness model is chosen. Acknowledgements distinguish received, accepted, rejected, and completed; receipt is not proof of actuation.

The frame passport is retained locally on its frame; it is not broadcast as routine swarm telemetry. After repair, an authorized service request may retrieve the record to match module identities and restore valid reference data. A successful record match does not replace post-service verification or safety certification.

## Safety and failure handling

- Loss of swarm communications must not disable local sensing, local interlocks, or the equipment controller's safe behavior.
- Nodes validate schema version, source, destination, sequence, payload size, integrity, authorization, units, and freshness before acting on a message.
- A timeout or invalid request produces an explicit fault/rejection status where communication is available; it must not be interpreted as permission to actuate.
- The light channel is status-only in this draft. LiDAR data exchange is the intended design, but must remain disabled on hardware until modulation, reception, scan-motor control, and safety behavior are verified.
- No timing limits, actuator bounds, fail-safe positions, or control laws are assigned here; those require the actual equipment specifications and system safety analysis.

## Python reference boundary

Python is selected for a non-flight reference model of message validation, channel-independent routing, duplicate handling, and simulated device adapters. Existing Python files in this repository are examples, not implementations of this protocol. This draft does not claim hard real-time behavior, radio/LiDAR/light driver support, authenticated transport, or real valve/engine/docking control.

The specialized Buzz swarm language is mentioned in older project notes but is not used by the current code. It is not selected for this first draft; Python is the requested prototype language.

## Decisions required before implementation

1. Select the radio, optical/LiDAR, and light-transceiver hardware, and provide their supported data rates, latency, range, addressing, and failure characteristics.
2. Confirm whether LiDAR supports a separate data mode and how data signaling is isolated from ranging and optical safety functions.
3. Define sensor and actuator models, local equipment interfaces, units, scales, calibration metadata, command bounds, interlocks, and safe states.
4. Choose serialization, transport framing, integrity/authentication mechanisms, key provisioning, and version negotiation.
5. Define node identity/session lifecycle, clock synchronization or an alternative freshness model, message priorities, retransmission policy, and channel failover.
6. Approve system-level safety requirements and test scenarios before any actuator adapter is implemented.
