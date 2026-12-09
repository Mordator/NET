import math
import unittest

from encoder_orientation_recovery import (
    Axis,
    AxisEncoderEstimator,
    AxisReading,
    EncoderStatus,
    RecoveryAction,
    ReferenceSource,
    RecoveryPhase,
    RestartOrientationProtocol,
    build_recovery_message,
)


class AxisEncoderEstimatorTests(unittest.TestCase):
    def test_cold_start_without_absolute_reference_is_unreferenced(self):
        estimator = AxisEncoderEstimator(Axis.YAW)

        estimate = estimator.update(
            AxisReading(Axis.YAW, 1.0, 0)
        )

        self.assertIsNone(estimate.angle_rad)
        self.assertEqual(estimate.status, EncoderStatus.UNREFERENCED)

    def test_relative_fine_counts_are_retained_without_claiming_absolute_angle(self):
        estimator = AxisEncoderEstimator(Axis.YAW)
        estimator.update(AxisReading(Axis.YAW, 1.0, 0))

        estimate = estimator.update(
            AxisReading(Axis.YAW, 1.1, 250)
        )

        self.assertIsNone(estimate.angle_rad)
        self.assertEqual(estimate.status, EncoderStatus.RELATIVE_ONLY)
        self.assertAlmostEqual(estimate.relative_angle_rad, math.radians(9.0))

    def test_index_event_can_establish_a_mechanical_reference(self):
        estimator = AxisEncoderEstimator(
            Axis.ROLL,
            index_zero_angle_rad=math.radians(12.0),
        )

        estimate = estimator.update(
            AxisReading(Axis.ROLL, 1.0, 0, index_seen=True)
        )

        self.assertAlmostEqual(estimate.angle_rad, math.radians(12.0))
        self.assertEqual(estimate.status, EncoderStatus.TRACKING)

    def test_absolute_magnetic_reading_seeds_angle_and_fine_track_updates_it(self):
        estimator = AxisEncoderEstimator(Axis.YAW, magnetic_tolerance_rad=0.01)
        first = estimator.update(
            AxisReading(Axis.YAW, 1.0, 0, magnetic_absolute_angle_rad=1.0)
        )
        fine_count = 10
        second_angle = 1.0 + 10 * (2.0 * math.pi / 10000)
        second = estimator.update(
            AxisReading(
                Axis.YAW,
                1.1,
                fine_count,
                magnetic_absolute_angle_rad=second_angle,
            )
        )

        self.assertAlmostEqual(first.angle_rad, 1.0)
        self.assertAlmostEqual(second.angle_rad, second_angle)
        self.assertEqual(second.status, EncoderStatus.TRACKING)

    def test_magnetic_and_optical_disagreement_is_flagged(self):
        estimator = AxisEncoderEstimator(Axis.ROLL)
        estimator.update(AxisReading(Axis.ROLL, 1.0, 0, 0.0))

        estimate = estimator.update(
            AxisReading(Axis.ROLL, 1.1, 100, 0.0)
        )

        self.assertEqual(estimate.status, EncoderStatus.CHANNEL_MISMATCH)
        self.assertFalse(estimate.magnetic_crosscheck_ok)

    def test_non_increasing_timestamp_does_not_change_state(self):
        estimator = AxisEncoderEstimator(Axis.PITCH)
        estimator.update(AxisReading(Axis.PITCH, 1.0, 0, 0.5))

        estimate = estimator.update(
            AxisReading(Axis.PITCH, 1.0, 1, 0.5)
        )

        self.assertEqual(estimate.status, EncoderStatus.STALE_SAMPLE)
        self.assertAlmostEqual(estimate.angle_rad, 0.5)
        self.assertAlmostEqual(estimate.relative_angle_rad, 0.0)

    def test_count_rate_reports_300_rotations_per_second(self):
        estimator = AxisEncoderEstimator(Axis.YAW)
        estimator.update(
            AxisReading(Axis.YAW, 0.0, 0, magnetic_absolute_angle_rad=0.25)
        )

        estimate = estimator.update(
            AxisReading(
                Axis.YAW,
                1.0,
                3_000_000,
                magnetic_absolute_angle_rad=0.25,
            )
        )

        self.assertAlmostEqual(estimate.rotations_per_second, 300.0)


class RestartOrientationProtocolTests(unittest.TestCase):
    def setUp(self):
        self.protocol = RestartOrientationProtocol(
            maximum_reference_rate_rad_s=0.01
        )

    def test_peer_fix_is_relative_not_absolute(self):
        status = self.protocol.observe_peer_relative_fix(timestamp_s=2.0)

        self.assertEqual(status.phase, RecoveryPhase.RELATIVE_ONLY)
        self.assertEqual(
            status.recommended_action,
            RecoveryAction.SEEK_ABSOLUTE_REFERENCE,
        )
        self.assertTrue(status.relative_peer_available)
        self.assertIsNone(status.absolute_attitude_wxyz)

    def test_stale_peer_fix_is_not_accepted(self):
        self.protocol.observe_peer_relative_fix(timestamp_s=2.0)

        status = self.protocol.observe_peer_relative_fix(timestamp_s=1.0)

        self.assertEqual(status.phase, RecoveryPhase.DEGRADED)
        self.assertEqual(status.relative_peer_timestamp_s, 2.0)

    def test_channel_fault_can_degrade_recovery_status(self):
        status = self.protocol.mark_degraded("optical channel mismatch")

        self.assertEqual(status.phase, RecoveryPhase.DEGRADED)
        self.assertEqual(
            status.recommended_action,
            RecoveryAction.HOLD_SAFE_AND_SEEK_REFERENCE,
        )
        self.assertEqual(status.reason, "optical channel mismatch")

    def test_recovery_payload_contains_boot_sequence_and_three_axes(self):
        axes = {}
        for axis in Axis:
            estimator = AxisEncoderEstimator(axis)
            axes[axis] = estimator.update(
                AxisReading(axis, 1.0, 0)
            )

        payload = build_recovery_message(
            "bot-01",
            "boot-abc",
            7,
            1.0,
            self.protocol.status(),
            axes,
        )

        self.assertEqual(payload["protocol"], "mk1.orientation-recovery")
        self.assertEqual(payload["boot_id"], "boot-abc")
        self.assertEqual(payload["sequence"], 7)
        self.assertEqual(set(payload["axes"]), {"roll", "pitch", "yaw"})
        self.assertIsNone(payload["reference"]["quaternion"])

    def test_star_fix_is_deferred_until_rate_is_low_enough(self):
        accepted = self.protocol.accept_absolute_fix(
            ReferenceSource.STAR_TRACKER,
            (1.0, 0.0, 0.0, 0.0),
            timestamp_s=3.0,
            body_rate_rad_s=0.02,
            uncertainty_rad=0.001,
        )
        self.assertFalse(accepted)
        self.assertEqual(self.protocol.status().phase, RecoveryPhase.WAITING_FOR_STABLE)
        self.assertEqual(
            self.protocol.status().recommended_action,
            RecoveryAction.REQUEST_CONTROLLED_DESPIN,
        )

        accepted = self.protocol.accept_absolute_fix(
            ReferenceSource.STAR_TRACKER,
            (2.0, 0.0, 0.0, 0.0),
            timestamp_s=4.0,
            body_rate_rad_s=0.005,
            uncertainty_rad=0.001,
        )
        status = self.protocol.status()

        self.assertTrue(accepted)
        self.assertEqual(status.phase, RecoveryPhase.ABSOLUTE_ALIGNED)
        self.assertEqual(
            status.recommended_action,
            RecoveryAction.VERIFY_BEFORE_RESUME,
        )
        self.assertEqual(status.absolute_attitude_wxyz, (1.0, 0.0, 0.0, 0.0))

    def test_external_reference_can_provide_absolute_attitude(self):
        accepted = self.protocol.accept_absolute_fix(
            ReferenceSource.EXTERNAL_REFERENCE,
            (1.0, 0.0, 0.0, 0.0),
            timestamp_s=5.0,
            body_rate_rad_s=0.005,
            uncertainty_rad=0.02,
        )

        self.assertTrue(accepted)
        self.assertEqual(
            self.protocol.status().reference_source,
            ReferenceSource.EXTERNAL_REFERENCE,
        )

    def test_peer_source_cannot_be_submitted_as_absolute_fix(self):
        with self.assertRaises(ValueError):
            self.protocol.accept_absolute_fix(
                ReferenceSource.PEER_RELATIVE,
                (1.0, 0.0, 0.0, 0.0),
                timestamp_s=1.0,
                body_rate_rad_s=0.0,
                uncertainty_rad=0.1,
            )


if __name__ == "__main__":
    unittest.main()
