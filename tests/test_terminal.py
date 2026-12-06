import io
import os
import unittest
from unittest.mock import patch

from hack_location.terminal import format_result, use_color


class TerminalTests(unittest.TestCase):
    def test_auto_color_respects_environment_and_pipes(self):
        stream = io.StringIO()
        with patch.dict(os.environ, {}, clear=True):
            self.assertFalse(use_color("auto", stream))
            stream.isatty = lambda: True
            with patch("hack_location.terminal.os.name", "posix"):
                self.assertTrue(use_color("auto", stream))
                with patch.dict(os.environ, {"NO_COLOR": ""}):
                    self.assertFalse(use_color("auto", stream))
                    self.assertTrue(use_color("always", stream))
                with patch.dict(os.environ, {"TERM": "dumb"}):
                    self.assertFalse(use_color("auto", stream))
                self.assertFalse(use_color("never", stream))

    def test_batch_summary_and_untrusted_terminal_content(self):
        output = format_result([
            {"success": True, "ip": "1.1.1.1"},
            {"success": False, "target": "bad", "error": "untrusted\033[31m\ntext"},
        ])
        self.assertIn("1/2 succeeded, 1 failed", output)
        self.assertIn("Lookup failed", output)
        self.assertNotIn("\033", output)
        self.assertIn("Unknown", output)


if __name__ == "__main__":
    unittest.main()
