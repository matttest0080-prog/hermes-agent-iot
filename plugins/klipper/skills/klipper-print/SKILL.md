---
name: klipper-print
description: "Check Klipper/Moonraker printer status and safely pause, resume, or cancel the current print with the klipper_status and klipper_control tools."
version: 1.0.0
author: Hermes Agent IoT
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Klipper, Moonraker, 3D-printing, IoT]
    category: iot
    requires_toolsets: [klipper]
---

# Klipper print status and control

Use this skill when the user wants to inspect a Klipper 3D printer through Moonraker or asks to
pause, resume, or cancel its current print.

## Tools

- `klipper_status` — read-only snapshot from Moonraker: print state, filename, progress,
  bed/extruder temperatures, and print duration.
- `klipper_control` — send exactly one of `pause`, `resume`, or `cancel` to the current print.
  Every call requires human approval; scheduled/unattended runs are refused. Arbitrary G-code,
  motion commands, heater changes, and configuration edits are not supported by this plugin.

## Workflow

1. Call `klipper_status` first and report the state, filename, progress, and temperatures.
   If the printer is idle, standby, complete, or offline, explain that there is no active print
   to control instead of sending a command.
2. Only call `klipper_control` when the user explicitly asks to pause, resume, or cancel.
   Confirm the intended action and the printer URL when there is any ambiguity.
3. Never retry a control action automatically after a denial, approval timeout, HTTP error, or
   ambiguous response; report the result and ask the user before trying again.
4. After a successful control request, call `klipper_status` once to verify the new state and
   report it.

## Configuration and safety

- The plugin must be enabled with `hermes plugins enable klipper`.
- Configure the Moonraker URL under `plugins.entries.klipper.settings.moonraker_url`
  (for example `hermes plugins config klipper`); default is `http://127.0.0.1:7125`.
- If the Moonraker instance requires authentication, set the `MOONRAKER_API_KEY` secret in the
  profile `.env` (never put credentials in the URL). Plain HTTP sends the key unencrypted on the
  network; prefer a trusted LAN or HTTPS reverse proxy.
- Do not use shell/curl to bypass the approval-gated tools for print control. Do not edit
  `printer.cfg` or send G-code unless the user separately asks for that work through the normal
  file/terminal tools.
