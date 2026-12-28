"""Moonraker HTTP client helpers for the opt-in Klipper plugin.

Only the three print-control endpoints are exposed; arbitrary G-code is intentionally not
available. The API key, when configured, is read through the plugin's declared secret and sent
in the ``X-Api-Key`` header. Errors never echo the key.
"""

from __future__ import annotations

import http.client
import json
import math
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit, urlunsplit
from urllib.request import Request, urlopen

DEFAULT_MOONRAKER_URL = "http://127.0.0.1:7125"
DEFAULT_TIMEOUT_SECONDS = 8.0
CONTROL_ENDPOINTS = {
    "pause": "/printer/print/pause",
    "resume": "/printer/print/resume",
    "cancel": "/printer/print/cancel",
}
STATUS_QUERY = "print_stats&heater_bed&extruder&virtual_sdcard&display_status"
_MAX_RESPONSE_BYTES = 1_000_000


class MoonrakerError(Exception):
    """A user-facing Moonraker request or configuration error."""


def _redact(text: str, secret: str | None) -> str:
    if secret:
        text = text.replace(secret, "***")
    return text


def normalise_base_url(raw: object) -> str:
    """Validate the configured Moonraker base URL and strip a trailing slash."""
    if not isinstance(raw, str) or not raw.strip():
        raise MoonrakerError(
            "Moonraker URL is not configured (set plugins.entries.klipper.settings.moonraker_url)."
        )
    parts = urlsplit(raw.strip())
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise MoonrakerError("Moonraker URL must be an http:// or https:// URL with a host.")
    if parts.username or parts.password:
        raise MoonrakerError(
            "Moonraker URL must not contain credentials; use the MOONRAKER_API_KEY setting instead."
        )
    if parts.query or parts.fragment:
        raise MoonrakerError("Moonraker URL must not contain a query string or fragment.")
    if ".." in parts.path.split("/"):
        raise MoonrakerError("Moonraker URL path must not contain '..'.")
    return urlunsplit((parts.scheme, parts.netloc, parts.path.rstrip("/"), "", ""))


def normalise_timeout(raw: object) -> float:
    """Coerce a configured timeout to the supported 1-30 second range."""
    value = DEFAULT_TIMEOUT_SECONDS
    if isinstance(raw, bool):
        return value
    if isinstance(raw, (int, float)):
        value = float(raw)
    elif isinstance(raw, str):
        try:
            value = float(raw)
        except ValueError:
            value = DEFAULT_TIMEOUT_SECONDS
    if not math.isfinite(value):
        return DEFAULT_TIMEOUT_SECONDS
    return max(1.0, min(value, 30.0))


def normalise_api_key(raw: object) -> str | None:
    if isinstance(raw, str) and raw.strip():
        return raw.strip()
    return None


def _request(
    base: str,
    method: str,
    path: str,
    *,
    query: str = "",
    timeout: float = DEFAULT_TIMEOUT_SECONDS,
    secret: str | None = None,
) -> Any:
    url = f"{base}{path}" + (f"?{query}" if query else "")
    headers = {"Accept": "application/json"}
    if secret:
        headers["X-Api-Key"] = secret
    data = None
    if method != "GET":
        headers["Content-Type"] = "application/json"
        data = b"{}"
    request = Request(url, data=data, headers=headers, method=method)
    try:
        with urlopen(request, timeout=timeout) as response:
            raw = response.read(_MAX_RESPONSE_BYTES + 1)
            if len(raw) > _MAX_RESPONSE_BYTES:
                raise MoonrakerError("Moonraker response exceeded the 1 MB limit.")
    except HTTPError as exc:
        detail = ""
        try:
            detail = exc.read(4096).decode("utf-8", errors="replace").strip()
        except (OSError, ValueError, http.client.HTTPException):
            detail = ""
        detail = _redact(detail[:300], secret)
        suffix = f": {detail}" if detail else ""
        raise MoonrakerError(f"Moonraker HTTP {exc.code} for {path}{suffix}") from None
    except (URLError, TimeoutError, OSError, http.client.HTTPException, ValueError) as exc:
        reason = _redact(str(getattr(exc, "reason", exc)), secret)
        raise MoonrakerError(f"Moonraker request failed for {path}: {reason}") from None
    try:
        payload = json.loads(raw.decode("utf-8", errors="replace"))
    except ValueError:
        raise MoonrakerError(f"Moonraker returned invalid JSON for {path}.") from None
    if not isinstance(payload, dict):
        raise MoonrakerError(f"Moonraker returned an unexpected response for {path}.")
    if "error" in payload:
        err = payload["error"]
        message = err.get("message") if isinstance(err, dict) else str(err)
        raise MoonrakerError(_redact(f"Moonraker error: {message}", secret))
    return payload.get("result")


def _number(value: object) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return round(float(value), 2)


def _object(value: object) -> dict[object, object]:
    return value if isinstance(value, dict) else {}


def error_json(exc: object) -> str:
    return json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False)


def status(
    raw_url: object,
    *,
    timeout: object = DEFAULT_TIMEOUT_SECONDS,
    api_key: object = None,
) -> str:
    """Read-only Moonraker status summary. Always returns a JSON string."""
    try:
        base = normalise_base_url(raw_url)
        secret = normalise_api_key(api_key)
        result = _request(
            base,
            "GET",
            "/printer/objects/query",
            query=STATUS_QUERY,
            timeout=normalise_timeout(timeout),
            secret=secret,
        )
        status_obj = _object(result.get("status")) if isinstance(result, dict) else {}
        ps = _object(status_obj.get("print_stats"))
        vs = _object(status_obj.get("virtual_sdcard"))
        bed = _object(status_obj.get("heater_bed"))
        ext = _object(status_obj.get("extruder"))
        raw_progress = vs.get("progress")
        progress_value = (
            float(raw_progress)
            if isinstance(raw_progress, (int, float)) and not isinstance(raw_progress, bool)
            else None
        )
        progress = (
            None
            if progress_value is None
            else round(max(0.0, min(1.0, progress_value)) * 100.0, 1)
        )
        temps = {
            "bed": {
                "current": _number(bed.get("temperature")),
                "target": _number(bed.get("target")),
            },
            "extruder": {
                "current": _number(ext.get("temperature")),
                "target": _number(ext.get("target")),
            },
        }
        summary = {
            "ok": True,
            "printer_url": base,
            "state": str(ps.get("state") or "unknown"),
            "filename": str(ps.get("filename") or ""),
            "message": str(ps.get("message") or ""),
            "progress_percent": progress,
            "print_duration_s": _number(ps.get("print_duration")),
            "total_duration_s": _number(ps.get("total_duration")),
            "temperatures_c": temps,
        }
        return json.dumps(summary, ensure_ascii=False)
    except (MoonrakerError, OSError, ValueError, TypeError, http.client.HTTPException) as exc:
        return error_json(exc)


def control(
    action: object,
    raw_url: object,
    *,
    timeout: object = DEFAULT_TIMEOUT_SECONDS,
    api_key: object = None,
) -> str:
    """Send pause/resume/cancel to Moonraker. Always returns a JSON string."""
    try:
        name = action.strip().lower() if isinstance(action, str) else ""
        if name not in CONTROL_ENDPOINTS:
            return json.dumps(
                {"ok": False, "error": "action must be one of: pause, resume, cancel."},
                ensure_ascii=False,
            )
        base = normalise_base_url(raw_url)
        _request(
            base,
            "POST",
            CONTROL_ENDPOINTS[name],
            timeout=normalise_timeout(timeout),
            secret=normalise_api_key(api_key),
        )
        return json.dumps(
            {"ok": True, "action": name, "message": f"Moonraker accepted the '{name}' request."},
            ensure_ascii=False,
        )
    except (MoonrakerError, OSError, ValueError, TypeError, http.client.HTTPException) as exc:
        return error_json(exc)
