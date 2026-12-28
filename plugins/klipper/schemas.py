"""Tool schemas for the opt-in Klipper / Moonraker plugin."""

KLIPPER_STATUS = {
    "name": "klipper_status",
    "description": (
        "Read Klipper printer status through Moonraker: print state, filename, progress, "
        "bed/extruder temperatures, and print duration. Read-only; does not move the printer."
    ),
    "parameters": {
        "type": "object",
        "properties": {},
        "additionalProperties": False,
    },
}

KLIPPER_CONTROL = {
    "name": "klipper_control",
    "description": (
        "Pause, resume, or cancel the current Klipper print through Moonraker. "
        "Each call requires human approval; scheduled/unattended runs are refused. "
        "Arbitrary G-code and firmware/configuration changes are not supported."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "action": {
                "type": "string",
                "enum": ["pause", "resume", "cancel"],
                "description": "Print control action to send to Moonraker.",
            },
        },
        "required": ["action"],
        "additionalProperties": False,
    },
}
