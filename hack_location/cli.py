"""Command-line interface for Hack Location."""
import argparse
import json
import sys
import time
from pathlib import Path

from . import __version__
from .client import lookup_ip
from .terminal import format_result, safe_text, style, use_color
from .utils import inspect_ip, inspect_subnet, positive_timeout, read_targets, resolve_hostname


def _timeout(value):
    try:
        return positive_timeout(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(str(exc)) from exc


def _color_argument(parser, default="auto"):
    parser.add_argument("--color", choices=("auto", "always", "never"), default=default,
                        help="Color mode (default: auto; respects NO_COLOR)")


def build_parser():
    parser = argparse.ArgumentParser(
        prog="hack-location", description="IP geolocation and practical network utilities.",
        epilog="Geolocation is approximate. Use only for lawful, authorized work.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    _color_argument(parser)
    commands = parser.add_subparsers(dest="command")
    for name, help_text in (
        ("lookup", "Look up a public IP, or your own public IP if omitted"),
        ("inspect", "Inspect an IPv4/IPv6 address offline"),
        ("subnet", "Calculate CIDR network details offline"),
        ("resolve", "Resolve a hostname to IPv4 and IPv6 addresses"),
        ("batch", "Look up IP addresses from a text file (maximum 100)"),
    ):
        command = commands.add_parser(name, help=help_text, description=help_text)
        _color_argument(command, default=argparse.SUPPRESS)
        if name == "lookup":
            command.add_argument("target", nargs="?", help="Public IPv4 or IPv6 address")
        else:
            command.add_argument("target", help="Input file" if name == "batch" else "Address, CIDR, or hostname")
        if name in ("lookup", "batch"):
            command.add_argument("--timeout", type=_timeout, default=10.0, help="HTTP timeout in seconds (default: 10)")
        command.add_argument("--json", action="store_true", help="Print JSON to stdout")
        command.add_argument("-o", "--output", type=Path, help="Save JSON to a new file (never overwrites)")
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    stdout_color = use_color(args.color, sys.stdout) if not getattr(args, "json", False) else False
    stderr_color = use_color(args.color, sys.stderr)
    if args.command is None:
        parser.print_help()
        return 0
    try:
        failed = False
        if args.command == "lookup":
            result = lookup_ip(args.target, timeout=args.timeout)
        elif args.command == "batch":
            result = []
            targets = read_targets(args.target)
            for index, target in enumerate(targets):
                if index:
                    time.sleep(1)
                try:
                    result.append(lookup_ip(target, timeout=args.timeout))
                except ValueError as exc:
                    result.append({"target": target, "success": False, "error": str(exc)})
                    failed = True
        else:
            result = {"inspect": inspect_ip, "subnet": inspect_subnet, "resolve": resolve_hostname}[args.command](args.target)
        serialized = json.dumps(result, indent=2, ensure_ascii=True) + "\n"
        if args.output:
            with args.output.open("x", encoding="utf-8") as handle:
                handle.write(serialized)
            print(style(f"Saved JSON to {args.output}", "success", stderr_color), file=sys.stderr)
        print(serialized.rstrip() if args.json else format_result(result, color=stdout_color))
        return 1 if failed else 0
    except (ValueError, OSError) as exc:
        print(style("Error:", "error", stderr_color) + " " + safe_text(exc), file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\n" + style("Cancelled.", "warning", stderr_color), file=sys.stderr)
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
