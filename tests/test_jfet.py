"""Unit tests for the JFET Analyzer (Lab 05).

Uses Python standard library unittest only. Covers acceptance cases J1–J6
from docs/validation.md plus additional boundary checks.
"""

import unittest

from src.jfet_model import transfer_current, transfer_curve
from src.self_bias import solve_self_bias


class TestTransferCharacteristic(unittest.TestCase):
    """Shockley transfer model: ID = IDSS * (1 - VGS/VP)^2."""

    def test_j1_vgs_zero_equals_idss(self):
        """J1: At VGS = 0 V, ID must equal IDSS."""
        id_ = transfer_current(8.0, -4.0, 0.0)
        self.assertAlmostEqual(id_, 8.0, places=6)

    def test_j2_vgs_equals_vp_cutoff(self):
        """J2: At VGS = VP, ID must be approximately zero (cutoff)."""
        id_ = transfer_current(8.0, -4.0, -4.0)
        self.assertAlmostEqual(id_, 0.0, places=6)

    def test_j3_vgs_minus_2(self):
        """J3: IDSS=8, VP=-4, VGS=-2 → ID = 8*(1-(-2)/(-4))^2 = 8*0.25 = 2 mA."""
        id_ = transfer_current(8.0, -4.0, -2.0)
        self.assertAlmostEqual(id_, 2.0, places=6)

    def test_vgs_below_vp_cutoff(self):
        """VGS < VP → cutoff, ID = 0."""
        id_ = transfer_current(8.0, -4.0, -5.0)
        self.assertAlmostEqual(id_, 0.0, places=6)

    def test_transfer_curve_shape(self):
        """Curve returns steps+1 points spanning [vgs_start, vgs_end]."""
        pts = transfer_curve(8.0, -4.0, -4.0, 0.0, steps=10)
        self.assertEqual(len(pts), 11)
        self.assertAlmostEqual(pts[0][0], -4.0)
        self.assertAlmostEqual(pts[-1][0], 0.0)
        self.assertAlmostEqual(pts[0][1], 0.0)      # cutoff at VP
        self.assertAlmostEqual(pts[-1][1], 8.0)     # IDSS at VGS=0

    def test_rejects_vgs_positive(self):
        """J6: VGS > 0 is out of scope → ValueError."""
        with self.assertRaises(ValueError):
            transfer_current(8.0, -4.0, 0.5)

    def test_rejects_vp_positive(self):
        """J6: VP >= 0 is invalid for N-channel JFET → ValueError."""
        with self.assertRaises(ValueError):
            transfer_current(8.0, 4.0, -2.0)

    def test_rejects_vp_zero(self):
        with self.assertRaises(ValueError):
            transfer_current(8.0, 0.0, -2.0)

    def test_rejects_nonpositive_idss(self):
        with self.assertRaises(ValueError):
            transfer_current(0.0, -4.0, -2.0)
        with self.assertRaises(ValueError):
            transfer_current(-1.0, -4.0, -2.0)


class TestSelfBiasQPoint(unittest.TestCase):
    """Self-bias DC operating point solver."""

    def test_j4_normal_qpoint(self):
        """J4: VDD=15, RD=2, RS=1, IDSS=8, VP=-4 → IDQ=2, VGSQ=-2, VDSQ=9, valid."""
        result = solve_self_bias(15.0, 2.0, 1.0, 8.0, -4.0)
        self.assertEqual(result.status, "valid")
        self.assertIsNone(result.warning)
        self.assertAlmostEqual(result.id_mA, 2.0, places=6)
        self.assertAlmostEqual(result.vgs_V, -2.0, places=6)
        self.assertAlmostEqual(result.vds_V, 9.0, places=6)

    def test_j5_low_vdd_warning(self):
        """J5: VDD=6 (from J4) → VDS = 0 < VGS - VP = 2 → warning."""
        result = solve_self_bias(6.0, 2.0, 1.0, 8.0, -4.0)
        self.assertEqual(result.status, "warning")
        self.assertIsNotNone(result.warning)
        self.assertAlmostEqual(result.id_mA, 2.0, places=6)
        self.assertAlmostEqual(result.vds_V, 0.0, places=6)

    def test_rejects_nonpositive_vdd(self):
        with self.assertRaises(ValueError):
            solve_self_bias(0.0, 2.0, 1.0, 8.0, -4.0)
        with self.assertRaises(ValueError):
            solve_self_bias(-5.0, 2.0, 1.0, 8.0, -4.0)

    def test_rejects_negative_rd(self):
        with self.assertRaises(ValueError):
            solve_self_bias(15.0, -1.0, 1.0, 8.0, -4.0)

    def test_rejects_nonpositive_rs(self):
        with self.assertRaises(ValueError):
            solve_self_bias(15.0, 2.0, 0.0, 8.0, -4.0)

    def test_rejects_nonpositive_idss(self):
        with self.assertRaises(ValueError):
            solve_self_bias(15.0, 2.0, 1.0, 0.0, -4.0)

    def test_rejects_positive_vp(self):
        with self.assertRaises(ValueError):
            solve_self_bias(15.0, 2.0, 1.0, 8.0, 4.0)

    def test_vgs_within_valid_range(self):
        """The computed VGSQ must always lie in [VP, 0] for valid results."""
        result = solve_self_bias(15.0, 2.0, 1.0, 8.0, -4.0)
        if result.status == "valid":
            self.assertGreaterEqual(result.vgs_V, -4.0)
            self.assertLessEqual(result.vgs_V, 0.0)


if __name__ == "__main__":
    unittest.main()
