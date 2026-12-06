import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from hack_location.cli import main


class CliTests(unittest.TestCase):
    def run_cli(self, args):
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            status = main(args)
        return status, stdout.getvalue(), stderr.getvalue()

    @patch("hack_location.cli.lookup_ip")
    def test_no_arguments_shows_help_without_network(self, lookup):
        status, output, _ = self.run_cli([])
        self.assertEqual(status, 0)
        self.assertIn("usage:", output)
        lookup.assert_not_called()

    def test_json_and_invalid_input(self):
        status, output, error = self.run_cli(["inspect", "::1", "--json"])
        self.assertEqual(status, 0)
        self.assertTrue(json.loads(output)["is_loopback"])
        status, output, error = self.run_cli(["inspect", "invalid"])
        self.assertEqual(status, 1)
        self.assertEqual(output, "")
        self.assertIn("Error:", error)

    def test_export_refuses_to_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "report.json"
            args = ["inspect", "127.0.0.1", "-o", str(output)]
            self.assertEqual(self.run_cli(args)[0], 0)
            original = output.read_text(encoding="utf-8")
            self.assertEqual(json.loads(original)["ip"], "127.0.0.1")
            self.assertEqual(self.run_cli(args)[0], 1)
            self.assertEqual(output.read_text(encoding="utf-8"), original)

    @patch("hack_location.cli.time.sleep")
    @patch("hack_location.cli.lookup_ip")
    def test_batch_keeps_successes_and_reports_failures(self, lookup, sleep):
        lookup.side_effect = [{"success": True, "ip": "1.1.1.1"}, ValueError("bad IP")]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "ips.txt"
            path.write_text("1.1.1.1\nbad\n", encoding="utf-8")
            status, output, _ = self.run_cli(["batch", str(path), "--json"])
        self.assertEqual(status, 1)
        results = json.loads(output)
        self.assertTrue(results[0]["success"])
        self.assertFalse(results[1]["success"])
        self.assertEqual(results[1]["error"], "bad IP")
        sleep.assert_called_once_with(1)

    def test_invalid_timeout_is_argument_error(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as error:
            main(["lookup", "1.1.1.1", "--timeout", "nan"])
        self.assertEqual(error.exception.code, 2)

    def test_color_modes_and_json_stays_clean(self):
        for args in (["--color", "always", "inspect", "::1"],
                     ["inspect", "::1", "--color", "always"]):
            status, output, _ = self.run_cli(args)
            self.assertEqual(status, 0)
            self.assertIn("\033[", output)
        for extra in ([], ["--color", "never"], ["--json", "--color", "always"]):
            status, output, _ = self.run_cli(["inspect", "::1", *extra])
            self.assertEqual(status, 0)
            self.assertNotIn("\033[", output)
            if "--json" in extra:
                self.assertEqual(json.loads(output)["ip"], "::1")

    def test_readable_sections_and_dns_addresses(self):
        _, output, _ = self.run_cli(["inspect", "127.0.0.1"])
        self.assertIn("IP address", output)
        self.assertIn("Classification", output)
        self.assertIn("Loopback", output)
        self.assertIn("Yes", output)
        with patch("hack_location.cli.resolve_hostname", return_value={
            "hostname": "example.com", "addresses": ["1.1.1.1", "::1"]
        }):
            _, output, _ = self.run_cli(["resolve", "example.com"])
        self.assertIn("DNS resolution", output)
        self.assertNotIn("['", output)
        self.assertIn("::1", output)


if __name__ == "__main__":
    unittest.main()
