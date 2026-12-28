"""Opt-in Klipper / Moonraker plugin: read-only status plus approval-gated print control.

Bundle plugin: discovered as ``klipper`` but loaded only when enabled via
``plugins.enabled`` (``hermes plugins enable klipper``). Settings live under
``plugins.entries.klipper.settings``; the optional API key is ``MOONRAKER_API_KEY`` in the
profile ``.env``. The plugin talks only to the configured Moonraker HTTP API and exposes
pause/resume/cancel — never arbitrary G-code.
"""

from __future__ import annotations

from pathlib import Path

from . import moonraker
from .schemas import KLIPPER_CONTROL, KLIPPER_STATUS


def register(ctx) -> None:
    def _status(args, **kwargs):
        return moonraker.status(ctx, args, **kwargs)

    def _control(args, **kwargs):
        return moonraker.control(ctx, args, **kwargs)

    ctx.register_tool(
        name="klipper_status",
        toolset="klipper",
        schema=KLIPPER_STATUS,
        handler=_status,
        description="Read Klipper print status from Moonraker.",
        emoji="🖨️",
    )
    ctx.register_tool(
        name="klipper_control",
        toolset="klipper",
        schema=KLIPPER_CONTROL,
        handler=_control,
        description="Pause, resume, or cancel the current Klipper print (approval required).",
        emoji="⏯️",
    )
    ctx.register_hook("pre_tool_call", lambda **kwargs: moonraker.pre_tool_call(ctx, **kwargs))
    skills_dir = Path(__file__).parent / "skills"
    if skills_dir.is_dir():
        for child in sorted(skills_dir.iterdir()):
            skill_md = child / "SKILL.md"
            if child.is_dir() and skill_md.is_file():
                ctx.register_skill(child.name, skill_md)
