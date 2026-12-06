"""Readable terminal reports with optional ANSI styling, without dependencies."""
import os

from . import __version__

RESET = "\033[0m"
STYLES = {"heading": "1;36", "label": "36", "success": "32", "error": "1;31", "muted": "90", "warning": "33"}


def safe_text(value):
    return "".join(char if char.isprintable() else " " for char in str(value))


def style(value, role, enabled):
    text = safe_text(value)
    return f"\033[{STYLES[role]}m{text}{RESET}" if enabled else text


def use_color(mode, stream):
    if mode == "never":
        return False
    if mode == "auto" and (
        "NO_COLOR" in os.environ or os.environ.get("TERM") == "dumb" or not stream.isatty()
    ):
        return False
    if os.name == "nt" and stream.isatty():
        # Enable ANSI processing for native Windows consoles when available.
        try:
            import ctypes
            import msvcrt
            from ctypes import wintypes

            kernel = ctypes.WinDLL("kernel32", use_last_error=True)
            kernel.GetConsoleMode.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
            kernel.SetConsoleMode.argtypes = [wintypes.HANDLE, wintypes.DWORD]
            handle = msvcrt.get_osfhandle(stream.fileno())
            current = wintypes.DWORD()
            if kernel.GetConsoleMode(handle, ctypes.byref(current)):
                if not kernel.SetConsoleMode(handle, current.value | 0x0004):
                    return mode == "always"
        except (AttributeError, OSError, ValueError):
            return mode == "always"
    return True


def _label(key):
    acronyms = {"ip", "isp", "asn", "cidr"}
    return " ".join(word.upper() if word in acronyms else word.capitalize() for word in key.split("_"))


def _rows(fields, color):
    labels = [_label(key) for key in fields]
    width = max(map(len, labels), default=0)
    rows = []
    for (key, value), label in zip(fields.items(), labels):
        prefix = "  " + style(f"{label:<{width}}", "label", color) + "  "
        if isinstance(value, list):
            rows.append(prefix + (safe_text(value[0]) if value else style("None", "muted", color)))
            rows.extend(" " * (width + 4) + safe_text(item) for item in value[1:])
        else:
            role = "error" if key == "error" else "muted" if value is None or value is False else "success" if value is True else None
            value = "Unknown" if value is None else "Yes" if value is True else "No" if value is False else value
            rows.append(prefix + (style(value, role, color) if role else safe_text(value)))
    return "\n".join(rows)


def _section(title, fields, color):
    return style(title, "heading", color) + "\n" + _rows(fields, color)


def _report(result, color):
    if result.get("success") is False:
        return _section("Lookup failed", {"target": result.get("target"), "error": result.get("error")}, color)
    if result.get("success") is True:
        connection = result.get("connection", {})
        return "\n\n".join([
            _section("Public IP", {"ip": result.get("ip")}, color),
            _section("Approximate location", {key: result.get(key) for key in
                     ("country", "region", "city", "latitude", "longitude")}, color),
            _section("Network", {"isp": connection.get("isp"), "organization": connection.get("org"),
                                 "asn": connection.get("asn"), "timezone": result.get("timezone", {}).get("id")}, color),
        ])
    if "hostname" in result:
        return _section("DNS resolution", result, color)
    if "network" in result:
        network = {key: value for key, value in result.items() if key not in ("first_host", "last_host", "host_count")}
        hosts = {key: result[key] for key in ("first_host", "last_host", "host_count")}
        return _section("Subnet", network, color) + "\n\n" + _section("Host range", hosts, color)
    address = {key: value for key, value in result.items() if not key.startswith("is_")}
    properties = {key.removeprefix("is_"): value for key, value in result.items() if key.startswith("is_")}
    return _section("IP address", address, color) + "\n\n" + _section("Classification", properties, color)


def format_result(result, color=False):
    header = style(f"HACK LOCATION  v{__version__}", "heading", color)
    divider = style("-" * 42, "muted", color)
    if isinstance(result, list):
        successful = sum(item.get("success") is True for item in result)
        summary = f"Batch complete: {successful}/{len(result)} succeeded, {len(result) - successful} failed"
        reports = [style(f"[{index}/{len(result)}]", "heading", color) + "\n" + _report(item, color)
                   for index, item in enumerate(result, 1)]
        content = style(summary, "warning" if successful != len(result) else "success", color)
        content += "\n\n" + "\n\n".join(reports)
    else:
        content = _report(result, color)
    return f"{header}\n{divider}\n\n{content}"
