"""HTTPS geolocation client. Only validated public IPs leave this process."""
import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from . import __version__
from .utils import parse_ip, positive_timeout

API_URL = "https://ipwho.is/"


class LookupError(ValueError):
    """An actionable lookup failure suitable for CLI display."""


def lookup_ip(target=None, timeout=10.0):
    timeout = positive_timeout(timeout)
    suffix = ""
    if target is not None:
        address = parse_ip(target)
        if not address.is_global or address.is_multicast:
            raise LookupError("Geolocation requires a public unicast IP address; use inspect for local addresses.")
        suffix = str(address)
    request = Request(API_URL + suffix, headers={
        "Accept": "application/json", "User-Agent": f"hack-location/{__version__}"
    })
    try:
        with urlopen(request, timeout=timeout) as response:
            body = response.read(1_048_577)
    except HTTPError as exc:
        if exc.code == 429:
            raise LookupError("Provider rate limit reached. Try again later.") from exc
        raise LookupError(f"Provider returned HTTP {exc.code}.") from exc
    except (URLError, OSError) as exc:
        raise LookupError(f"Unable to reach the geolocation provider: {exc}") from exc
    if len(body) > 1_048_576:
        raise LookupError("The provider returned an unexpectedly large response.")
    try:
        result = json.loads(body)
    except (ValueError, UnicodeError) as exc:
        raise LookupError("The provider returned an invalid JSON response.") from exc
    if not isinstance(result, dict):
        raise LookupError("The provider returned an unexpected response.")
    if result.get("success") is not True:
        raise LookupError(str(result.get("message") or "The provider could not locate this IP."))
    try:
        returned_ip = parse_ip(result.get("ip", ""))
    except (ValueError, AttributeError) as exc:
        raise LookupError("The provider response is missing a valid IP address.") from exc
    if suffix and returned_ip != address:
        raise LookupError("The provider returned a different IP address.")
    for field in ("connection", "timezone"):
        if field in result and not isinstance(result[field], dict):
            raise LookupError(f"The provider returned an invalid {field} field.")
    return result
