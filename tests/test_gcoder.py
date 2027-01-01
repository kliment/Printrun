"""Test suite for `printrun/gcoder.py`."""
# How to run the tests (requires Python 3.11+):
#   python3 -m unittest discover tests

# Standard libraries:
import unittest

# Custom libraries:
from printrun import gcoder


class TestG28Homing(unittest.TestCase):
    """Tests for G28 homing coordinate tracking in `gcoder.GCode`."""

    def test_g28_without_axes_homes_all(self):
        gc = gcoder.GCode(["G1 X10 Y20 Z5 F100", "G28"])
        line = gc.lines[1]
        self.assertEqual((line.current_x, line.current_y, line.current_z), (0.0, 0.0, 0.0))

    def test_g28_single_axis_zero_preserves_other_axes(self):
        for cmd, expected in (
            ("G28 X0", (0.0, 20.0, 5.0)),
            ("G28 Y0", (10.0, 0.0, 5.0)),
            ("G28 Z0", (10.0, 20.0, 0.0)),
        ):
            with self.subTest(cmd=cmd):
                gc = gcoder.GCode(["G1 X10 Y20 Z5 F100", cmd])
                line = gc.lines[1]
                self.assertEqual(
                    (line.current_x, line.current_y, line.current_z),
                    expected,
                )

    def test_g28_multiple_axes_zero_preserves_remaining_axis(self):
        gc = gcoder.GCode(["G1 X10 Y20 Z5 F100", "G28 X0 Y0"])
        line = gc.lines[1]
        self.assertEqual((line.current_x, line.current_y, line.current_z), (0.0, 0.0, 5.0))

    def test_g28_all_axes_zero_homes_all(self):
        gc = gcoder.GCode(["G1 X10 Y20 Z5 F100", "G28 X0 Y0 Z0"])
        line = gc.lines[1]
        self.assertEqual((line.current_x, line.current_y, line.current_z), (0.0, 0.0, 0.0))

    def test_g28_nonzero_axis_preserves_other_axes(self):
        gc = gcoder.GCode(["G1 X10 Y20 Z5 F100", "G28 X10"])
        line = gc.lines[1]
        self.assertEqual((line.current_x, line.current_y, line.current_z), (0.0, 20.0, 5.0))

    def test_g28_single_axis_zero_resets_only_homed_offset(self):
        gc = gcoder.GCode(
            [
                "G1 X10 Y20 Z5 F100",
                "G92 X0 Y0 Z0",
                "G28 X0",
                "G1 X1 Y1 Z1",
            ],
            home_pos=(2.0, 3.0, 4.0),
        )
        homing_line = gc.lines[2]
        self.assertEqual(
            (homing_line.current_x, homing_line.current_y, homing_line.current_z),
            (2.0, 20.0, 5.0),
        )
        move_line = gc.lines[3]
        self.assertEqual(
            (move_line.current_x, move_line.current_y, move_line.current_z),
            (1.0, 21.0, 6.0),
        )
