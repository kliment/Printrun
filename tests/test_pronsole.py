"""Test suite for `printrun/pronsole.py`"""
# How to run the tests (requires Python 3.11+):
#   python3 -m unittest discover tests

import tempfile
import unittest
from pathlib import Path

try:
    from printrun.pronsole import pronsole
except ModuleNotFoundError as err:
    # Unlike printcore, pronsole needs wxPython and other dependencies
    raise unittest.SkipTest(f"{err.name} is not installed") from err


class TestLoadRC(unittest.TestCase):
    """Test the loading of configuration files"""

    def setUp(self):
        tmp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(tmp_dir.cleanup)
        self.tmp_path = Path(tmp_dir.name)
        self.console = pronsole()
        self.console.config_dir = self.tmp_path / "config"
        self.default_speed = self.console.settings.xy_feedrate

    def write_rc(self, content):
        rc_file = self.tmp_path / "damaged.ini"
        rc_file.write_bytes(content)
        return rc_file

    def test_valid_file(self):
        self.console.load_rc(self.write_rc(b"set xy_feedrate 1234\n"))
        self.assertTrue(self.console.rc_loaded)
        self.assertEqual(self.console.settings.xy_feedrate, 1234)

    def test_damaged_file(self):
        rc_file = self.write_rc(b"set xy_feedrate 1234\n\xff\xfe\n")
        with self.assertLogs(level="ERROR") as logs:
            self.console.load_rc(rc_file)
        self.assertIn(rc_file.name, logs.output[0])
        self.assertFalse(self.console.rc_loaded)
        self.assertFalse(self.console.processing_rc)

    def test_damaged_file_is_not_applied_halfway(self):
        # Long enough for the first lines to be read before the bad bytes
        content = (b"set xy_feedrate 1234\nmacro foo\n"
                   + b"  G1 X1\n" * 5000 + b"\xff\n")
        with self.assertLogs(level="ERROR"):
            self.console.load_rc(self.write_rc(content))
        self.assertEqual(self.console.settings.xy_feedrate, self.default_speed)
        self.assertFalse(hasattr(self.console, "cur_macro_def"))


if __name__ == "__main__":
    unittest.main()
