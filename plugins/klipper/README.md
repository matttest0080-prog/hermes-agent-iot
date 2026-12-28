# Klipper / Moonraker plugin (opt-in)

Bundled, opt-in plugin for Klipper through Moonraker. It gives Hermes read-only status and
approval-gated pause/resume/cancel control, plus the bundled `klipper:klipper-print` skill. It
does **not** expose arbitrary G-code or firmware/configuration changes.

Availability: included from `pi2-lite` and wheel builds/releases after 1.1.0. The published
1.1.0 wheel predates this plugin and does not contain it.

## Enable and configure

```bash
hermes plugins enable klipper
hermes plugins config klipper   # set moonraker_url (default http://127.0.0.1:7125)
```

Optional API key (kept in the profile `.env`, read through Hermes's secret scope):

```bash
echo 'MOONRAKER_API_KEY=your-key' >> "${HERMES_HOME:-$HOME/.hermes}/.env"
chmod 600 "${HERMES_HOME:-$HOME/.hermes}/.env"
```

Settings live under `plugins.entries.klipper.settings`:

| Key | Default | Purpose |
| --- | --- | --- |
| `moonraker_url` | `http://127.0.0.1:7125` | Moonraker HTTP API base URL (http/https, no credentials/query/fragment) |
| `timeout_seconds` | `8` | Request timeout (1–30 s) |

## Tools

- `klipper_status` — GET `/printer/objects/query` for print state, filename, progress,
  bed/extruder temperatures, and print duration. Read-only.
- `klipper_control` — POST `/printer/print/pause`, `/printer/print/resume`, or
  `/printer/print/cancel`. A `pre_tool_call` hook escalates every call to human approval;
  `cancel` forces a fresh prompt each time. Scheduled/cron runs block control entirely.

## Security notes

- Only the configured Moonraker URL is contacted; URLs with credentials are rejected.
- `MOONRAKER_API_KEY` is sent as `X-Api-Key` and redacted from errors.
- Plain HTTP sends the API key unencrypted; use a trusted LAN or HTTPS reverse proxy.
- Tested against a mock Moonraker HTTP server; real-printer hardware validation is still
  required for your Klipper/Moonraker version.
