import ipaddress
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from hack_location.utils import (
    inspect_ip, inspect_subnet, parse_ip, positive_timeout, read_targets, resolve_hostname,
)


class UtilityTests(unittest.TestCase):
    def test_inspection_and_validation(self):
        self.assertTrue(inspect_ip("127.0.0.1")["is_loopback"])
        self.assertEqual(inspect_ip("::1")["version"], 6)
        for value in ("bad", "https://1.1.1.1", "fe80::1%eth0", ""):
            with self.subTest(value=value), self.assertRaises(ValueError):
                parse_ip(value)

    def test_finite_positive_timeout(self):
        self.assertEqual(positive_timeout("0.5"), 0.5)
        for value in ("0", "-1", "nan", "inf", "bad"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                positive_timeout(value)

    def test_subnet_ranges_match_standard_library(self):
        for cidr in ("192.168.1.42/24", "10.0.0.0/31", "10.0.0.1/32",
                     "2001:db8::/124", "2001:db8::/127", "2001:db8::1/128"):
            with self.subTest(cidr=cidr):
                result = inspect_subnet(cidr)
                network = ipaddress.ip_network(cidr, strict=False)
                hosts = list(network.hosts())
                self.assertEqual(result["network"], str(network))
                self.assertEqual(result["first_host"], str(hosts[0]))
                self.assertEqual(result["last_host"], str(hosts[-1]))
                self.assertEqual(result["host_count"], len(hosts))

    def test_large_ipv6_network(self):
        self.assertEqual(inspect_subnet("::/0")["total_addresses"], 2 ** 128)

    def test_batch_comments_deduplication_and_empty_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "targets.txt"
            path.write_text("\ufeff# example\n1.1.1.1 # comment\n\n1.1.1.1\n::1\n", encoding="utf-8")
            self.assertEqual(read_targets(path), ["1.1.1.1", "::1"])
            path.write_text("# empty\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                read_targets(path)
            path.write_text("\n".join(str(i) for i in range(101)), encoding="utf-8")
            with self.assertRaises(ValueError):
                read_targets(path)

    @patch("hack_location.utils.socket.getaddrinfo")
    def test_dns_deduplicates_and_rejects_urls(self, resolve):
        resolve.return_value = [(None, None, None, None, ("1.1.1.1", 0))] * 2
        self.assertEqual(resolve_hostname("example.com")["addresses"], ["1.1.1.1"])
        resolve.reset_mock()
        for target in ("https://example.com", "example.com:443", "-bad.com", ""):
            with self.subTest(target=target), self.assertRaises(ValueError):
                resolve_hostname(target)
        resolve.assert_not_called()


if __name__ == "__main__":
    unittest.main()
