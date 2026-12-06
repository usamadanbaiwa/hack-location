import json
import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError

from hack_location.client import LookupError, lookup_ip


class ClientTests(unittest.TestCase):
    @patch("hack_location.client.urlopen")
    def test_valid_response_uses_https_and_timeout(self, open_url):
        response = {"success": True, "ip": "1.1.1.1", "country": "Australia"}
        open_url.return_value.__enter__.return_value.read.return_value = json.dumps(response).encode()
        self.assertEqual(lookup_ip("1.1.1.1", timeout=3), response)
        request = open_url.call_args.args[0]
        self.assertEqual(request.full_url, "https://ipwho.is/1.1.1.1")
        self.assertEqual(open_url.call_args.kwargs["timeout"], 3)

    @patch("hack_location.client.urlopen")
    def test_non_public_and_invalid_inputs_make_no_request(self, open_url):
        for target in ("127.0.0.1", "192.168.0.1", "::1", "224.0.0.1", "bad", "1.1.1.1/path"):
            with self.subTest(target=target), self.assertRaises(ValueError):
                lookup_ip(target)
        open_url.assert_not_called()

    @patch("hack_location.client.urlopen")
    def test_provider_failure_and_malformed_responses(self, open_url):
        for body in (b"not json", b"[]", b'{"success": false, "message": "reserved range"}',
                     b'{"success": true}', b'{"success": true, "ip": "8.8.8.8"}',
                     b'{"success": true, "ip": "1.1.1.1", "timezone": null}'):
            with self.subTest(body=body), self.assertRaises(LookupError):
                open_url.return_value.__enter__.return_value.read.return_value = body
                lookup_ip("1.1.1.1")

    @patch("hack_location.client.urlopen")
    def test_network_failures(self, open_url):
        for error, message in (
            (HTTPError("url", 429, "limited", {}, None), "rate limit"),
            (HTTPError("url", 503, "unavailable", {}, None), "HTTP 503"),
            (URLError("offline"), "Unable to reach"),
            (TimeoutError("timed out"), "Unable to reach"),
        ):
            with self.subTest(error=error), self.assertRaisesRegex(LookupError, message):
                open_url.side_effect = error
                lookup_ip("1.1.1.1")

    @patch("hack_location.client.urlopen")
    def test_oversized_response(self, open_url):
        open_url.return_value.__enter__.return_value.read.return_value = b"x" * 1_048_577
        with self.assertRaisesRegex(LookupError, "unexpectedly large"):
            lookup_ip("1.1.1.1")

    @patch("hack_location.client.urlopen")
    def test_own_ip_request(self, open_url):
        open_url.return_value.__enter__.return_value.read.return_value = b'{"success": true, "ip": "1.1.1.1"}'
        lookup_ip()
        self.assertEqual(open_url.call_args.args[0].full_url, "https://ipwho.is/")


if __name__ == "__main__":
    unittest.main()
