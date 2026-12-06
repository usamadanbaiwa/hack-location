# Hack Location

**IP geolocation and network utilities, rebuilt for everyday use.**

[![Tests](https://github.com/usamadanbaiwa/hack-location/actions/workflows/tests.yml/badge.svg)](https://github.com/usamadanbaiwa/hack-location/actions/workflows/tests.yml)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)
![Runtime dependencies: zero](https://img.shields.io/badge/runtime_dependencies-zero-brightgreen)

Hack Location began as a Python and cybersecurity learning project. Version 2 turns that original IP lookup script into a small, readable toolkit with a proper command-line interface, reusable utilities, and cross-platform installation.

Maintained by [Usama Danbaiwa](https://github.com/usamadanbaiwa).

## What you can do

| Command | Purpose | Network access |
| --- | --- | --- |
| `lookup` | Approximate location, ISP, organization, ASN, and timezone for a public IP | HTTPS to ipwho.is |
| `inspect` | IPv4/IPv6 classification and reverse DNS pointer | None |
| `subnet` | CIDR normalization, netmask, address range, and host count | None |
| `resolve` | Resolve a hostname to unique IPv4/IPv6 addresses | System DNS resolver |
| `batch` | Sequential IP lookups from a file, with per-address results | HTTPS to ipwho.is |

Every command supports sectioned terminal reports with aligned labels, automatic color, `--json`, and JSON file export. There are no third-party runtime dependencies, API keys, banners to install, or artificial delays in single lookups. Batch requests are paced one second apart.

## Quick start

Install **Python 3.10 or newer** and Git, then:

```sh
git clone https://github.com/usamadanbaiwa/hack-location.git
cd hack-location
python main.py --help
python main.py inspect 127.0.0.1
python main.py lookup 1.1.1.1
```

Use `python3` instead of `python` if that is how your system exposes Python 3. You can run everything directly from the checkout without installing the package.

### Install the command

Create a virtual environment:

```sh
python -m venv .venv
```

Activate it on Linux/macOS:

```sh
source .venv/bin/activate
```

Or in Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Then install from this checkout:

```sh
python -m pip install -e .
hack-location --help
hack-location --version
```

If PowerShell blocks activation, use `.venv\Scripts\python.exe -m pip install -e .` and `.venv\Scripts\hack-location.exe --help` directly.

### Termux

```sh
pkg update
pkg install python git
git clone https://github.com/usamadanbaiwa/hack-location.git
cd hack-location
python main.py --help
```

Python 2 and `figlet` are no longer needed.

## Usage

### Terminal appearance

Reports use cyan headings and labels, green success messages, red errors, and
muted secondary information. IP, location, network, and classification details
are grouped into sections. DNS addresses appear on separate lines, and batch
reports include a success/failure summary and numbered results.

Color is enabled automatically in supported interactive terminals. Redirected
output stays plain, and `NO_COLOR` or `TERM=dumb` disables automatic color.
You can override the behavior before or after the subcommand:

```sh
python main.py inspect 127.0.0.1 --color always
python main.py --color never subnet 192.168.1.0/24
```

`--color` accepts `auto`, `always`, or `never`. An explicit `always` overrides
`NO_COLOR`. JSON output and exported files never contain styling or headings.

### Public IP lookup

```sh
# Your current public egress IP (the provider sees your connection)
python main.py lookup

# A specific IPv4 or IPv6 address
python main.py lookup 1.1.1.1
python main.py lookup 2606:4700:4700::1111

# Machine-readable output and an HTTP timeout
python main.py lookup 8.8.8.8 --json --timeout 5
```

The HTTPS provider is [ipwho.is](https://ipwhois.io/documentation). Responses depend on its availability, data quality, and current free-service limits. HTTP 429 produces a rate-limit error; the tool does not retry automatically. The timeout applies to HTTP operations, not system DNS resolution.

Only public unicast IP addresses are sent for explicit lookups. Private, loopback, multicast, and other non-global addresses can be inspected locally instead. `lookup` accepts IP literals; use `resolve` first for a hostname, then choose an address to look up.

### Offline IP inspection

```sh
python main.py inspect 192.168.1.10
python main.py inspect ::1 --json
```

Example:

```text
HACK LOCATION  v2.0.0
------------------------------------------

IP address
  IP               127.0.0.1
  Version          4
  Reverse Pointer  1.0.0.127.in-addr.arpa

Classification
  Global       No
  Private      Yes
  Loopback     Yes
  Link Local   No
  Multicast    No
  Reserved     No
  Unspecified  No
```

Classification follows Python's `ipaddress` module; some special-purpose address classifications differ between Python releases. A reverse pointer is the DNS name for a potential PTR lookup; this command does not perform a PTR query.

### Subnet calculator

```sh
python main.py subnet 192.168.1.42/24
python main.py subnet 2001:db8::/64 --json
```

Host bits are normalized (`192.168.1.42/24` becomes `192.168.1.0/24`). Host ranges follow Python's `ipaddress.hosts()` conventions, including IPv4 `/31` and `/32`, and IPv6 `/127` and `/128`. Networks are calculated arithmetically rather than expanded into a list, so large IPv6 ranges are safe to inspect.

### DNS resolution

```sh
python main.py resolve example.com
```

Uses your operating system's DNS resolver. Enter a hostname without a scheme, path, or port. Internationalized hostnames are supported through IDNA. This lists addresses; it does not scan ports or query arbitrary DNS record types.

### Batch lookup and export

```sh
python main.py batch examples/targets.txt --json
python main.py batch examples/targets.txt --output results.json
python main.py inspect 127.0.0.1 --output local-ip.json
```

Input files contain one IP per line. Blank lines and `#` comments are ignored, duplicates are removed in order, and batches are limited to 100 unique entries. Invalid entries and failed lookups are recorded with `success: false` while remaining entries continue.

`--output` writes UTF-8 JSON and refuses to overwrite existing files. The parent directory must already exist. Normal output stays on stdout; errors and save notices go to stderr. Exports may contain IP/location data, so review them before sharing or committing.

### Other entry points

```sh
python -m hack_location --help
hack-location inspect 127.0.0.1
```

`main.py` is the new source entry file. The old `U-location.py` filename remains a compatibility launcher and accepts the same new CLI arguments. Running without a subcommand prints help and makes no network requests.

Exit codes: `0` success/help, `1` operational failure or any failed batch entry, `2` invalid CLI arguments, `130` interrupted with Ctrl+C.

## Accuracy and privacy

IP geolocation estimates a network's location. It cannot reveal a person's precise physical address, identify a person, or track a device in real time. VPNs, mobile networks, proxies, and ISP routing can make results misleading.

Online lookup sends the requested IP and your connection's public IP to the provider. DNS resolution uses your configured resolver. Offline inspection and subnet calculation send no requests. Use the toolkit for learning, troubleshooting, and authorized research, and respect the provider's terms and applicable laws.

## Updating

From your checkout, review or commit local changes before updating:

```sh
git pull --ff-only
```

If you installed the command, refresh its metadata afterward:

```sh
python -m pip install -e .
```

The old updater that removed and recloned the project has been retired.

## Development

```sh
python -m pip install -e .
python -m unittest discover -s tests -v
```

Tests mock provider and DNS responses, so the suite needs no internet access. GitHub Actions runs the suite and CLI smoke checks on Windows and Linux with Python 3.10, 3.13, and 3.14.

```text
hack_location/
  cli.py         Argument parsing, output, and command dispatch
  client.py      HTTPS provider client and response validation
  utils.py       IP/CIDR helpers, DNS resolution, and batch input
  terminal.py    Report layout, colors, and terminal detection
main.py          Source checkout entry point
tests/           Offline regression tests
examples/        Sample batch input
```

Read [CONTRIBUTING.md](CONTRIBUTING.md) for the contribution workflow, [SECURITY.md](SECURITY.md) for vulnerability reporting, and [CHANGELOG.md](CHANGELOG.md) for the modernization notes.

## Project history and licensing

This project keeps its original `hack-location` name while moving from an early learning script to a maintainable Python package. The GitHub account is now **[usamadanbaiwa](https://github.com/usamadanbaiwa)**.

No license has been selected for this repository. Public availability does not by itself grant an open-source license; contact the maintainer about reuse or redistribution.
