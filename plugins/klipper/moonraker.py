"""Moonraker HTTP client and handlers for the opt-in Klipper plugin.

Only the three print-control endpoints are exposed; arbitrary G-code is intentionally not
available. The API key, when configured, is read through the plugin's declared secret and sent
in the ``X-Api-Key`` header. Errors never echo the key.
"""

from __future__ import annotations

import json
import time
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit, urlunsplit
from urllib.request import Request, urlopen

DEFAULT_MOONRAKER_URL = "http://127.0.0.1:7125"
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


def _base_url(ctx) -> str:
    raw = ctx.get_config("moonraker_url", default=DEFAULT_MOONRAKER_URL)
    if not isinstance(raw, str) or not raw.strip():
        raise MoonrakerError("Moonraker URL is not configured (set plugins.entries.klipper.settings.moonraker_url).")
    raw = raw.strip()
    parts = urlsplit(raw)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise MoonrakerError("Moonraker URL must be an http:// or https:// URL with a host.")
    if parts.username or parts.password:
        raise MoonrakerError("Moonraker URL must not contain credentials; use the MOONRAKER_API_KEY setting instead.")
    if parts.query or parts.fragment:
        raise MoonrakerError("Moonraker URL must not contain a query string or fragment.")
    if ".." in parts.path.split("/"):
        raise MoonrakerError("Moonraker URL path must not contain '..'.")
    return urlunsplit((parts.scheme, parts.netloc, parts.path.rstrip("/"), "", ""))


def _timeout(ctx) -> float:
    raw = ctx.get_config("timeout_seconds", default=8)
    try:
        value = float(raw)
    except (TypeError, ValueError):
        value = 8.0
    return max(1.0, min(value, 30.0))


def _api_key(ctx) -> str | None:
    getter = getattr(ctx, "declared_secret", None)
    if not callable(getter):
        return None
    try:
        value = getter("MOONRAKER_API_KEY")
    except Exception:
        return None
    return value.strip() if isinstance(value, str) and value.strip() else None


def _request(ctx, method: str, path: str, query: str = "") -> Any:
    base = _base_url(ctx)
    url = f"{base}{path}" + (f"?{query}" if query else "")
    key = _api_key(ctx)
    headers = {"Accept": "application/json"}
    if key:
        headers["X-Api-Key"] = key
    data = None
    if method != "GET":
        headers["Content-Type"] = "application/json"
        data = b"{}"
    request = Request(url, data=data, headers=headers, method=method)
    try:
        with urlopen(request, timeout=_timeout(ctx)) as response:
            raw = response.read(_MAX_RESPONSE_BYTES + 1)
            if len(raw) > _MAX_RESPONSE_BYTES:
                raise MoonrakerError("Moonraker response exceeded the 1 MB limit.")
    except HTTPError as exc:
        detail = ""
        try:
            detail = exc.read(4096).decode("utf-8", errors="replace").strip()
        except Exception:
            detail = ""
        detail = _redact(detail[:300], key)
        suffix = f": {detail}" if detail else ""
        raise MoonrakerError(f"Moonraker HTTP {exc.code} for {path}{suffix}") from None
    except (URLError, TimeoutError, OSError) as exc:
        reason = _redact(str(getattr(exc, "reason", exc)), key)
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
        raise MoonrakerError(_redact(f"Moonraker error: {message}", key))
    return payload.get("result")


def _number(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return round(float(value), 2)


def _error(exc: Exception) -> str:
    return json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False)


def status(ctx, args: dict | None = None, **_: Any) -> str:
    """Read-only Moonraker status summary. Always returns a JSON string."""
    try:
        base = _base_url(ctx)
        result = _request(ctx, "GET", "/printer/objects/query", STATUS_QUERY)
        status_obj = (result or {}).get("status") if isinstance(result, dict) else {}
        if not isinstance(status_obj, dict):
            status_obj = {}
        ps = status_obj.get("print_stats") if isinstance(status_obj.get("print_stats"), dict) else {}
        vs = status_obj.get("virtual_sdcard") if isinstance(status_obj.get("virtual_sdcard"), dict) else {}
        bed = status_obj.get("heater_bed") if isinstance(status_obj.get("heater_bed"), dict) else {}
        ext = status_obj.get("extruder") if isinstance(status_obj.get("extruder"), dict) else {}
        raw_progress = vs.get("progress")
        if not isinstance(raw_progress, (int, float)) or isinstance(raw_progress, bool):
            raw_progress = None
        progress = None if raw_progress is None else round(max(0.0, min(1.0, float(raw_progress))) * 100.0, 1)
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
    except Exception as exc:
        return _error(exc)


def control(ctx, args: dict | None = None, **_: Any) -> str:
    """Send pause/resume/cancel to Moonraker. Always returns a JSON string."""
    try:
        action = str((args or {}).get("action") or "").strip().lower()
        if action not in CONTROL_ENDPOINTS:
            return json.dumps(
                {"ok": False, "error": "action must be one of: pause, resume, cancel."},
                ensure_ascii=False,
            )
        _request(ctx, "POST", CONTROL_ENDPOINTS[action])
        return json.dumps(
            {"ok": True, "action": action, "message": f"Moonraker accepted the '{action}' request."},
            ensure_ascii=False,
        )
    except Exception as exc:
        return _error(exc)


def pre_tool_call(ctx, tool_name: str = "", args: dict | None = None, **_: Any) -> dict[str, str] | None:
    """Require approval for pause/resume/cancel; block control during scheduled/unattended runs."""
    if tool_name != "klipper_control":
        return None
    action = str((args or {}).get("action") or "").strip().lower()
    if action not in CONTROL_ENDPOINTS:
        return None
    try:
        cron = getattr(ctx, "current_cron_execution", None)
        if callable(cron) and cron() is not None:
            return {
                "action": "block",
                "message": (
                    "Klipper control is disabled during scheduled or unattended cron runs; "
                    "only read-only klipper_status is allowed there."
                ),
            }
    except Exception:
        return {
            "action": "block",
            "message": "Klipper control could not verify the execution context, so it was blocked.",
        }
    try:
        base = _base_url(ctx)
    except Exception:
        base = DEFAULT_MOONRAKER_URL
    message = (
        f"Allow Klipper '{action}' on {base}? This sends a print-control command to the printer."
    )
    if action == "cancel":
        rule_key = f"klipper_control:cancel:{base}:{time.time_ns()}"
    else:
        rule_key = f"klipper_control:{action}:{base}"
    return {"action": "approve", "message": message, "rule_key": rule_key}
