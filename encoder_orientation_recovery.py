"""Reference model for optical/magnetic encoder readings and restart recovery.

This module models decoded sensor data and recovery states only. It is not a
hardware driver, attitude filter, or flight-control implementation.
"""

from dataclasses import dataclass
from enum import Enum
from math import isfinite, pi, sqrt
from typing import Any, Dict, Mapping, Optional, Tuple


TAU = 2.0 * pi
OPTICAL_DIVISIONS_PER_TURN = 10000
Quaternion = Tuple[float, float, float, float]


class Axis(str, Enum):
    ROLL = "roll"
    PITCH = "pitch"
    YAW = "yaw"


class EncoderStatus(str, Enum):
    UNREFERENCED = "unreferenced"
    RELATIVE_ONLY = "relative_only"
    TRACKING = "tracking"
    CHANNEL_MISMATCH = "channel_mismatch"
    STALE_SAMPLE = "stale_sample"


class RecoveryPhase(str, Enum):
    SAFE_BOOT = "safe_boot"
    RELATIVE_ONLY = "relative_only"
    WAITING_FOR_STABLE = "waiting_for_stable"
    ABSOLUTE_ALIGNED = "absolute_aligned"
    DEGRADED = "degraded"


class RecoveryAction(str, Enum):
    HOLD_SAFE = "hold_safe"
    SEEK_ABSOLUTE_REFERENCE = "seek_absolute_reference"
    REQUEST_CONTROLLED_DESPIN = "request_controlled_despin"
    HOLD_SAFE_AND_SEEK_REFERENCE = "hold_safe_and_seek_reference"
    VERIFY_BEFORE_RESUME = "verify_before_resume"


class ReferenceSource(str, Enum):
    EXTERNAL_REFERENCE = "external_reference"
    STAR_TRACKER = "star_tracker"
    EARTH_REFERENCE = "earth_reference"
    PEER_RELATIVE = "peer_relative"


@dataclass(frozen=True)
class AxisReading:
    """Decoded readings for one axis, sampled at one timestamp.

    The optical count is cumulative since this process started. The sensor
    adapter must decode direction and define whether a count means a slot or edge.
    """

    axis: Axis
    timestamp_s: float
    optical_count_total: int
    magnetic_absolute_angle_rad: Optional[float] = None
    index_seen: bool = False


@dataclass(frozen=True)
class AxisEstimate:
    axis: Axis
    timestamp_s: Optional[float]
    angle_rad: Optional[float]
    relative_angle_rad: float
    status: EncoderStatus
    magnetic_crosscheck_ok: Optional[bool]
    rotation_rate_rad_s: Optional[float]
    magnetic_residual_rad: Optional[float] = None

    @property
    def rotations_per_second(self) -> Optional[float]:
        if self.rotation_rate_rad_s is None:
            return None
        return self.rotation_rate_rad_s / TAU


def normalize_angle_rad(angle_rad: float) -> float:
    if not isfinite(angle_rad):
        raise ValueError("angle_rad must be finite")
    return angle_rad % TAU


def signed_angle_difference(target_rad: float, reference_rad: float) -> float:
    """Return the shortest signed target-minus-reference angle."""

    return (normalize_angle_rad(target_rad - reference_rad + pi) - pi)


class AxisEncoderEstimator:
    """Estimate one axis from a 10,000-division optical ring and magnetic angle."""

    def __init__(
        self,
        axis: Axis,
        optical_divisions_per_turn: int = OPTICAL_DIVISIONS_PER_TURN,
        magnetic_zero_offset_rad: float = 0.0,
        index_zero_angle_rad: float = 0.0,
        magnetic_tolerance_rad: float = 0.01,
    ) -> None:
        if type(optical_divisions_per_turn) is not int or optical_divisions_per_turn <= 0:
            raise ValueError("optical_divisions_per_turn must be a positive integer")
        if not isfinite(magnetic_zero_offset_rad) or not isfinite(index_zero_angle_rad):
            raise ValueError("encoder reference offsets must be finite")
        if not isfinite(magnetic_tolerance_rad) or magnetic_tolerance_rad < 0:
            raise ValueError("magnetic_tolerance_rad must be finite and non-negative")
        self.axis = axis
        self.optical_divisions_per_turn = optical_divisions_per_turn
        self.magnetic_zero_offset_rad = magnetic_zero_offset_rad
        self.index_zero_angle_rad = index_zero_angle_rad
        self.magnetic_tolerance_rad = magnetic_tolerance_rad
        self.cold_start()

    def cold_start(self) -> None:
        self._angle_rad: Optional[float] = None
        self._relative_angle_rad = 0.0
        self._last_timestamp_s: Optional[float] = None
        self._last_count: Optional[int] = None
        self._status = EncoderStatus.UNREFERENCED
        self._magnetic_crosscheck_ok: Optional[bool] = None
        self._rotation_rate_rad_s: Optional[float] = None
        self._magnetic_residual_rad: Optional[float] = None

    def estimate(self) -> AxisEstimate:
        return AxisEstimate(
            axis=self.axis,
            timestamp_s=self._last_timestamp_s,
            angle_rad=self._angle_rad,
            relative_angle_rad=self._relative_angle_rad,
            status=self._status,
            magnetic_crosscheck_ok=self._magnetic_crosscheck_ok,
            rotation_rate_rad_s=self._rotation_rate_rad_s,
            magnetic_residual_rad=self._magnetic_residual_rad,
        )

    def update(self, reading: AxisReading) -> AxisEstimate:
        if reading.axis != self.axis:
            raise ValueError("reading axis does not match this estimator")
        if not isfinite(reading.timestamp_s) or reading.timestamp_s < 0:
            raise ValueError("timestamp_s must be finite and non-negative")
        if type(reading.optical_count_total) is not int:
            raise ValueError("optical_count_total must be an integer")
        if reading.magnetic_absolute_angle_rad is not None and not isfinite(
            reading.magnetic_absolute_angle_rad
        ):
            raise ValueError("magnetic absolute angle must be finite")

        if (
            self._last_timestamp_s is not None
            and reading.timestamp_s <= self._last_timestamp_s
        ):
            stale = self.estimate()
            return AxisEstimate(
                axis=stale.axis,
                timestamp_s=stale.timestamp_s,
                angle_rad=stale.angle_rad,
                relative_angle_rad=stale.relative_angle_rad,
                status=EncoderStatus.STALE_SAMPLE,
                magnetic_crosscheck_ok=None,
                rotation_rate_rad_s=None,
                magnetic_residual_rad=stale.magnetic_residual_rad,
            )

        self._magnetic_residual_rad = None
        self._magnetic_crosscheck_ok = None
        if self._last_count is None:
            if reading.magnetic_absolute_angle_rad is not None:
                self._angle_rad = normalize_angle_rad(
                    reading.magnetic_absolute_angle_rad
                    + self.magnetic_zero_offset_rad
                )
                self._status = EncoderStatus.TRACKING
            elif reading.index_seen:
                self._angle_rad = normalize_angle_rad(self.index_zero_angle_rad)
                self._status = EncoderStatus.TRACKING
            else:
                self._status = EncoderStatus.UNREFERENCED
        else:
            elapsed_s = reading.timestamp_s - self._last_timestamp_s
            count_delta = reading.optical_count_total - self._last_count
            fine_delta_rad = count_delta * TAU / self.optical_divisions_per_turn
            self._relative_angle_rad += fine_delta_rad
            self._rotation_rate_rad_s = fine_delta_rad / elapsed_s
            predicted_angle = (
                None
                if self._angle_rad is None
                else normalize_angle_rad(self._angle_rad + fine_delta_rad)
            )

            if reading.index_seen:
                if predicted_angle is None:
                    predicted_angle = normalize_angle_rad(self.index_zero_angle_rad)
                else:
                    index_error = signed_angle_difference(
                        self.index_zero_angle_rad, predicted_angle
                    )
                    if abs(index_error) <= self.magnetic_tolerance_rad:
                        predicted_angle = normalize_angle_rad(self.index_zero_angle_rad)
                        self._magnetic_crosscheck_ok = True
                    else:
                        self._magnetic_crosscheck_ok = False

            if reading.magnetic_absolute_angle_rad is not None:
                magnetic_angle = normalize_angle_rad(
                    reading.magnetic_absolute_angle_rad
                    + self.magnetic_zero_offset_rad
                )
                if predicted_angle is None:
                    predicted_angle = magnetic_angle
                else:
                    self._magnetic_residual_rad = signed_angle_difference(
                        magnetic_angle, predicted_angle
                    )
                    if abs(self._magnetic_residual_rad) <= self.magnetic_tolerance_rad:
                        predicted_angle = magnetic_angle
                        self._magnetic_crosscheck_ok = True
                    else:
                        self._magnetic_crosscheck_ok = False

            self._angle_rad = predicted_angle
            if self._angle_rad is None:
                self._status = EncoderStatus.RELATIVE_ONLY
            else:
                self._status = EncoderStatus.TRACKING

        if self._magnetic_crosscheck_ok is False:
            self._status = EncoderStatus.CHANNEL_MISMATCH

        self._last_timestamp_s = reading.timestamp_s
        self._last_count = reading.optical_count_total
        return self.estimate()


@dataclass(frozen=True)
class RecoveryStatus:
    phase: RecoveryPhase
    absolute_attitude_wxyz: Optional[Quaternion]
    reference_source: Optional[ReferenceSource]
    reference_timestamp_s: Optional[float]
    uncertainty_rad: Optional[float]
    relative_peer_available: bool
    relative_peer_timestamp_s: Optional[float]
    reason: str

    @property
    def recommended_action(self) -> RecoveryAction:
        actions = {
            RecoveryPhase.SAFE_BOOT: RecoveryAction.HOLD_SAFE,
            RecoveryPhase.RELATIVE_ONLY: RecoveryAction.SEEK_ABSOLUTE_REFERENCE,
            RecoveryPhase.WAITING_FOR_STABLE: RecoveryAction.REQUEST_CONTROLLED_DESPIN,
            RecoveryPhase.ABSOLUTE_ALIGNED: RecoveryAction.VERIFY_BEFORE_RESUME,
            RecoveryPhase.DEGRADED: RecoveryAction.HOLD_SAFE_AND_SEEK_REFERENCE,
        }
        return actions[self.phase]


def build_recovery_message(
    node_id: str,
    boot_id: str,
    sequence: int,
    timestamp_s: float,
    recovery: RecoveryStatus,
    axes: Mapping[Axis, AxisEstimate],
) -> Dict[str, Any]:
    """Build a JSON-compatible orientation-recovery payload."""

    if not node_id.strip() or not boot_id.strip():
        raise ValueError("node_id and boot_id must not be empty")
    if type(sequence) is not int or sequence < 0:
        raise ValueError("sequence must be a non-negative integer")
    if not isfinite(timestamp_s) or timestamp_s < 0:
        raise ValueError("timestamp_s must be finite and non-negative")
    if any(axis not in axes or axes[axis].axis != axis for axis in Axis):
        raise ValueError("an estimate matching each roll, pitch, and yaw axis is required")

    attitude = recovery.absolute_attitude_wxyz
    reference = {
        "source": (
            recovery.reference_source.value
            if recovery.reference_source is not None
            else None
        ),
        "timestamp_s": recovery.reference_timestamp_s,
        "frame": "body_to_inertial" if attitude is not None else None,
        "quaternion_order": "wxyz" if attitude is not None else None,
        "quaternion": list(attitude) if attitude is not None else None,
        "uncertainty_rad": recovery.uncertainty_rad,
    }
    axis_payload = {
        axis.value: {
            "timestamp_s": axes[axis].timestamp_s,
            "angle_rad": axes[axis].angle_rad,
            "relative_angle_rad": axes[axis].relative_angle_rad,
            "status": axes[axis].status.value,
            "magnetic_crosscheck_ok": axes[axis].magnetic_crosscheck_ok,
            "rotation_rate_rad_s": axes[axis].rotation_rate_rad_s,
            "rotation_rate_rev_s": axes[axis].rotations_per_second,
            "magnetic_residual_rad": axes[axis].magnetic_residual_rad,
        }
        for axis in Axis
    }
    return {
        "protocol": "mk1.orientation-recovery",
        "version": 1,
        "node_id": node_id,
        "boot_id": boot_id,
        "sequence": sequence,
        "timestamp_s": timestamp_s,
        "phase": recovery.phase.value,
        "recommended_action": recovery.recommended_action.value,
        "reason": recovery.reason,
        "reference": reference,
        "peer_relative_reference": {
            "available": recovery.relative_peer_available,
            "timestamp_s": recovery.relative_peer_timestamp_s,
        },
        "axes": axis_payload,
    }


def _normalize_quaternion(quaternion_wxyz: Quaternion) -> Quaternion:
    if len(quaternion_wxyz) != 4 or any(
        not isfinite(value) for value in quaternion_wxyz
    ):
        raise ValueError("attitude quaternion must contain four finite values")
    norm = sqrt(sum(value * value for value in quaternion_wxyz))
    if norm == 0.0:
        raise ValueError("attitude quaternion must not be zero")
    return (
        quaternion_wxyz[0] / norm,
        quaternion_wxyz[1] / norm,
        quaternion_wxyz[2] / norm,
        quaternion_wxyz[3] / norm,
    )


class RestartOrientationProtocol:
    """Track absolute/relative orientation recovery after a system reboot."""

    def __init__(self, maximum_reference_rate_rad_s: float) -> None:
        if (
            not isfinite(maximum_reference_rate_rad_s)
            or maximum_reference_rate_rad_s < 0
        ):
            raise ValueError("maximum reference rate must be finite and non-negative")
        self.maximum_reference_rate_rad_s = maximum_reference_rate_rad_s
        self.cold_start()

    def cold_start(self) -> None:
        self._phase = RecoveryPhase.SAFE_BOOT
        self._attitude: Optional[Quaternion] = None
        self._source: Optional[ReferenceSource] = None
        self._reference_timestamp_s: Optional[float] = None
        self._last_reference_attempt_s: Optional[float] = None
        self._uncertainty_rad: Optional[float] = None
        self._relative_peer_available = False
        self._relative_peer_timestamp_s: Optional[float] = None
        self._reason = "absolute attitude has not been reacquired"

    def observe_peer_relative_fix(self, timestamp_s: float) -> RecoveryStatus:
        if not isfinite(timestamp_s) or timestamp_s < 0:
            raise ValueError("peer fix timestamp must be finite and non-negative")
        if (
            self._relative_peer_timestamp_s is not None
            and timestamp_s <= self._relative_peer_timestamp_s
        ):
            if self._attitude is None:
                self._phase = RecoveryPhase.DEGRADED
            self._reason = "peer-relative reference timestamp is stale"
            return self.status()

        self._relative_peer_available = True
        self._relative_peer_timestamp_s = timestamp_s
        if self._attitude is None:
            self._phase = RecoveryPhase.RELATIVE_ONLY
            self._reason = "peer supplied relative localization only"
        return self.status()

    def mark_degraded(self, reason: str) -> RecoveryStatus:
        if not reason.strip():
            raise ValueError("degraded-state reason must not be empty")
        self._phase = RecoveryPhase.DEGRADED
        self._reason = reason
        return self.status()

    def accept_absolute_fix(
        self,
        source: ReferenceSource,
        attitude_wxyz: Quaternion,
        timestamp_s: float,
        body_rate_rad_s: float,
        uncertainty_rad: float,
    ) -> bool:
        if not isfinite(timestamp_s) or timestamp_s < 0:
            raise ValueError("reference timestamp must be finite and non-negative")
        if not isfinite(body_rate_rad_s) or body_rate_rad_s < 0:
            raise ValueError("body rate must be finite and non-negative")
        if not isfinite(uncertainty_rad) or uncertainty_rad < 0:
            raise ValueError("uncertainty must be finite and non-negative")
        if source not in (
            ReferenceSource.EXTERNAL_REFERENCE,
            ReferenceSource.STAR_TRACKER,
            ReferenceSource.EARTH_REFERENCE,
        ):
            raise ValueError("peer-relative measurements cannot establish absolute attitude")
        if (
            self._last_reference_attempt_s is not None
            and timestamp_s <= self._last_reference_attempt_s
        ):
            self._phase = RecoveryPhase.DEGRADED
            self._reason = "absolute reference timestamp is stale"
            return False
        self._last_reference_attempt_s = timestamp_s

        if body_rate_rad_s > self.maximum_reference_rate_rad_s:
            self._phase = RecoveryPhase.WAITING_FOR_STABLE
            self._reason = "body rate exceeds configured reference-acquisition limit"
            return False

        self._attitude = _normalize_quaternion(attitude_wxyz)
        self._source = source
        self._reference_timestamp_s = timestamp_s
        self._uncertainty_rad = uncertainty_rad
        self._phase = RecoveryPhase.ABSOLUTE_ALIGNED
        self._reason = "absolute attitude reference accepted"
        return True

    def status(self) -> RecoveryStatus:
        return RecoveryStatus(
            phase=self._phase,
            absolute_attitude_wxyz=self._attitude,
            reference_source=self._source,
            reference_timestamp_s=self._reference_timestamp_s,
            uncertainty_rad=self._uncertainty_rad,
            relative_peer_available=self._relative_peer_available,
            relative_peer_timestamp_s=self._relative_peer_timestamp_s,
            reason=self._reason,
        )
