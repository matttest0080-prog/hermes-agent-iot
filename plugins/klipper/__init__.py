"""Opt-in Klipper / Moonraker plugin: read-only status plus approval-gated print control.

Bundle plugin: discovered as ``klipper`` but loaded only when enabled via
``plugins.enabled`` (``hermes plugins enable klipper``). Settings live under
``plugins.entries.klipper.settings``; the optional API key is ``MOONRAKER_API_KEY`` in the
profile ``.env``. The plugin talks only to the configured Moonraker HTTP API and exposes
pause/resume/cancel — never arbitrary G-code.
"""

from __future__ import annotations

import time
from typing import Literal

from hermes_sdk import HookContext, Plugin, ToolCall, tool
from hermes_sdk.hooks import RequestApproval, ToolBlock, ToolProposed

from . import moonraker

plugin = Plugin()


def _connection_settings(ctx: ToolCall) -> tuple[object, object, object]:
    settings = ctx.services.settings
    secrets = ctx.services.secrets
    return (
        settings.get("moonraker_url", moonraker.DEFAULT_MOONRAKER_URL),
        settings.get("timeout_seconds", moonraker.DEFAULT_TIMEOUT_SECONDS),
        secrets.get("MOONRAKER_API_KEY"),
    )


@plugin.tool(
    toolset="klipper",
    emoji="🖨️",
    summary="Read Klipper printer status through Moonraker",
)
def klipper_status(ctx: ToolCall) -> str:
    """Read Klipper printer status through Moonraker: print state, filename, progress,
    bed/extruder temperatures, and print duration. Read-only; does not move the printer.
    """
    raw_url, raw_timeout, raw_key = _connection_settings(ctx)
    return moonraker.status(raw_url, timeout=raw_timeout, api_key=raw_key)


@plugin.tool(
    toolset="klipper",
    emoji="⏯️",
    summary="Pause, resume, or cancel the current Klipper print",
)
def klipper_control(ctx: ToolCall, action: Literal["pause", "resume", "cancel"]) -> str:
    """Pause, resume, or cancel the current Klipper print through Moonraker. Each call
    requires human approval; scheduled/unattended runs are refused. Arbitrary G-code and
    firmware/configuration changes are not supported.
    """
    raw_url, raw_timeout, raw_key = _connection_settings(ctx)
    return moonraker.control(action, raw_url, timeout=raw_timeout, api_key=raw_key)


@plugin.on(tool.before_call)
def guard_tool_call(ctx: HookContext, event: ToolProposed) -> RequestApproval | ToolBlock | None:
    """Gate Klipper control behind human approval and block scheduled/unattended runs."""
    if event.tool_name != "klipper_control":
        return None
    raw_action = event.args.get("action")
    action = raw_action.strip().lower() if isinstance(raw_action, str) else ""
    if action not in moonraker.CONTROL_ENDPOINTS:
        return None
    try:
        cron_execution = ctx.session.cron
    except (RuntimeError, AttributeError):
        return ToolBlock(
            "Klipper control could not verify the execution context, so it was blocked."
        )
    if cron_execution is not None:
        return ToolBlock(
            "Klipper control is disabled during scheduled or unattended cron runs; "
            "only read-only klipper_status is allowed there."
        )
    try:
        base = moonraker.normalise_base_url(
            ctx.services.settings.get("moonraker_url", moonraker.DEFAULT_MOONRAKER_URL)
        )
    except (moonraker.MoonrakerError, ValueError, RuntimeError):
        base = moonraker.DEFAULT_MOONRAKER_URL
    message = (
        f"Allow Klipper '{action}' on {base}? This sends a print-control command to the printer."
    )
    if action == "cancel":
        rule_key = f"klipper_control:cancel:{base}:{time.time_ns()}"
    else:
        rule_key = f"klipper_control:{action}:{base}"
    return RequestApproval(message, rule_key)


plugin.skill(
    "klipper-print",
    "skills/klipper-print/SKILL.md",
    "Check Klipper print status and safely pause, resume, or cancel a print.",
)
