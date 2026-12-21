# Hermes Agent IoT 1.0.7 release record

## Published artifact

- Package: [`hermes-agent-iot 1.0.7`](https://pypi.org/project/hermes-agent-iot/1.0.7/).
- Annotated tag: [`iot-v1.0.7`](https://github.com/matttest0080-prog/hermes-agent-iot/releases/tag/iot-v1.0.7) (tag object `af1709cd`), targeting merge commit `c5a2c35752d42b167d5082524e68acd8b1184a78` (PR #101, on top of the upstream-sync merge `eff6bada89`, PR #99, and catalog split PR #100).
- Tag publisher: [GitHub Actions run 50706410632](https://github.com/matttest0080-prog/hermes-agent-iot/actions/runs/50706410632), succeeded on 2026-12-21.
- Published file: `hermes_agent_iot-1.0.7-py3-none-any.whl` (wheel-only; no sdist), 19,482,608 bytes.
- PyPI upload time: `2026-12-21T01:22:00.483823Z`.
- SHA-256: `7c402a74c40a08971580225f4a152d05e3c2293d5b63cd4635181442aac8735d`.
- `requires-python`: `>=3.11,<3.15` — the same range as upstream.

The version names the upstream release this tree follows: **upstream `v1.0.7`** plus the fork's patches. It is not upstream's own build.

## What this release contains

- **PR #99** synced the fork from upstream `v1.0.6` to upstream **`v1.0.7`** (`364f6582`, 398 non-merge commits across 925 files since v1.0.6; upstream's release notes call it a patch rollup whose full curated notes ship with v1.1.0). The sync carries upstream's security/auth/secret-lifecycle hardening (including Gemini URL hostname checks, dashboard auth/OIDC revocation, MCP OAuth token/resource binding, terminal plugin-secret filtering, kanban attachment containment, OAuth credential temp-file permissions, and Windows secret-file DACL), plus the updated local-runtime, desktop, gateway, messaging, and plugin-catalog changes. `uv.lock` keeps `filelock 4.6.1`; `pnpm-lock.yaml` was regenerated with the merged workspace overrides.
- **PR #100** imported the two upstream v1.0.7 catalog entry updates (`google.yaml`, `nvidia-switchyard.yaml`) through the catalog data-only admission gate; the README admission-rule update and its docs mirror stayed together in PR #99.
- **PR #101** bumped `pyproject.toml`, profile extras' self-references, `hermes_cli/__init__.py` `_FALLBACK_VERSION` and `uv.lock` to `1.0.7`, and widened the Telegram rich-message linearity CI bound from 1.0 s to 3.0 s (linear runs took ~1.1–1.3 s on loaded 4-worker runners; the per-run rescan bug it guards against took seconds).
- Fork patches retained: independent `browser-harness-hermes-compat`, Pillow 13 compatibility, the `agent.minimum_tool_context_length` floor, MQTT tool support, the Pi 2 / `armv7l` PATH fallback (`_user_tools_first` catches `pm.user_facing`'s unsupported-architecture error), the Pi 2 local-llama setup preset, the manual-only `install-e2e.yml` triggers, and the Pi 2 minimal profile (no desktop/web bundle/JS toolchain).

## What changed for installs

`pip install 'hermes-agent-iot[minimal]==1.0.7'` remains the complete Python 3.13 Pi 2 install; `aiohttp` stays optional and is not installed by `[minimal]`. As before, upgrade in a fresh venv or rebuild the validation environment rather than mixing old and new browser distributions.

## Raspberry Pi 2 validation

The **published PyPI wheel** (`7c402a74…`) was downloaded on the same physical Raspberry Pi 2 Model B Rev. 1.1 (`armv7l`, 32-bit, 921 MiB RAM, Raspbian 13 trixie, Python 3.13.5), checked against the PyPI SHA-256 above, and force-reinstalled into the existing 1.0.6 test venv:

- Install over the existing 1.0.6 environment took **4m 47s**; `hermes --version` reported `Hermes Agent v1.0.7 (2026.11.9)`.
- `pip check`: `No broken requirements found.`; `import aiohttp` check: **absent** (`aiohttp present: False`).
- One-shot remote-model turns (`qwen/qwen3.7-flash` via OpenRouter): `PI2-1.0.7-OK` in **150 s** on the first run after installation (bytecode compilation of the new wheel) and `PI2-1.0.7-OK-2` in **45 s** on the second.
- Tool-calling turn with the terminal tool: `uname -m` completed in **1.7 s** and the assistant answered `V107-TOOLS armv7l` in **48 s**.

The earlier [1.0.6 validation record](release-v1.0.6.md) and the [1.0.1 / 1.0.0 records](../README_PI2.md) remain historical; the version-specific validation for this release is the published 1.0.7 wheel above.
