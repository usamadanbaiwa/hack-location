"""Input validation and offline network inspection."""
import ipaddress
import math
import re
import socket
from pathlib import Path


def positive_timeout(value):
    number = float(value)
    if not math.isfinite(number) or number <= 0:
        raise ValueError("Timeout must be a finite number greater than zero.")
    return number


def parse_ip(value):
    try:
        address = ipaddress.ip_address(value.strip())
    except ValueError as exc:
        raise ValueError("Enter a valid IPv4 or IPv6 address.") from exc
    if getattr(address, "scope_id", None):
        raise ValueError("Scoped IPv6 addresses are not supported.")
    return address


def inspect_ip(value):
    address = parse_ip(value)
    return {
        "ip": str(address), "version": address.version,
        "is_global": address.is_global, "is_private": address.is_private,
        "is_loopback": address.is_loopback, "is_link_local": address.is_link_local,
        "is_multicast": address.is_multicast, "is_reserved": address.is_reserved,
        "is_unspecified": address.is_unspecified, "reverse_pointer": address.reverse_pointer,
    }


def inspect_subnet(value):
    try:
        network = ipaddress.ip_network(value.strip(), strict=False)
    except ValueError as exc:
        raise ValueError("Enter a valid IPv4 or IPv6 network in CIDR notation.") from exc
    # Compute endpoints without enumerating hosts, including huge IPv6 networks.
    first, last = network.network_address, network.broadcast_address
    if network.version == 4 and network.prefixlen < 31:
        first += 1
        last -= 1
    elif network.version == 6 and network.prefixlen < 127:
        first += 1
    return {
        "network": str(network), "version": network.version,
        "prefix_length": network.prefixlen, "netmask": str(network.netmask),
        "first_address": str(network.network_address), "last_address": str(network.broadcast_address),
        "total_addresses": network.num_addresses,
        "first_host": str(first), "last_host": str(last), "host_count": int(last) - int(first) + 1,
    }


def resolve_hostname(value):
    hostname = value.strip().rstrip(".")
    try:
        hostname = hostname.encode("idna").decode("ascii")
    except UnicodeError as exc:
        raise ValueError("Enter a valid hostname, without a URL or port.") from exc
    if len(hostname) > 253 or any(
        not re.fullmatch(r"[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?", label)
        for label in hostname.split(".")
    ):
        raise ValueError("Enter a valid hostname, without a URL or port.")
    try:
        records = socket.getaddrinfo(hostname, None, type=socket.SOCK_STREAM)
    except OSError as exc:
        raise ValueError(f"Could not resolve {hostname}: {exc}") from exc
    addresses = sorted({record[4][0] for record in records})
    if not addresses:
        raise ValueError(f"No addresses found for {hostname}.")
    return {"hostname": hostname, "addresses": addresses}


def read_targets(filename):
    lines = Path(filename).read_text(encoding="utf-8-sig").splitlines()
    targets = list(dict.fromkeys(line.split("#", 1)[0].strip() for line in lines))
    targets = [target for target in targets if target]
    if not targets:
        raise ValueError("The input file contains no IP addresses.")
    if len(targets) > 100:
        raise ValueError("Batch lookups accept at most 100 unique addresses.")
    return targets
