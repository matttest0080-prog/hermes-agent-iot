# Hermes Agent IoT 1.0.6 release record

## Published artifact

- Package: [`hermes-agent-iot 1.0.6`](https://pypi.org/project/hermes-agent-iot/1.0.6/).
- Annotated tag: [`iot-v1.0.6`](https://github.com/matttest0080-prog/hermes-agent-iot/releases/tag/iot-v1.0.6) (tag object `5c7c7fad`), targeting merge commit `a6580e43b305b8143a6587d967711d4f5c9a25c9` (PR #96, on top of the upstream-sync merge `5ac770bbe3`, PR #95).
- Tag publisher: [GitHub Actions run 50216181235](https://github.com/matttest0080-prog/hermes-agent-iot/actions/runs/50216181235), succeeded on 2026-12-18.
- Published file: `hermes_agent_iot-1.0.6-py3-none-any.whl` (wheel-only; no sdist), 19,390,668 bytes.
- PyPI upload time: `2026-12-18T03:29:03.133769Z`.
- SHA-256: `ef6ca1227d2a841d302fb0bafae45a28c864e0a8cd037de779dc10f3ca3d8428`.
- `requires-python`: `>=3.11,<3.15` — the same range as upstream.

The version names the upstream release this tree follows: **upstream `v1.0.6`** plus the fork's patches. It is not upstream's own build.

## What this release contains

- **PR #95** synced the fork from upstream `v1.0.0` to upstream **`v1.0.6`** (5,546 upstream commits): plugin-catalog refreshed from upstream and re-validated, GitHub workflow updates adapted to the fork's hosted runners, lockfiles regenerated (`uv.lock`, `pnpm-lock.yaml`, `requirements/pi2/*.lock`), and `nix/pnpm-deps-hash` refreshed. The upstream security fix for `GHSA-jhq9-2fj9-wjvq` / `CVE-2026-153026` (dashboard git-review routes and worktree creation reject option-shaped revisions) is included.
- Upstream's `scripts/releases/pick_tags.py` replaced the removed shell release picker in install/update E2E, and the fork's `iot-v*` / Pi 2 tag triggers and 12-hour schedule were preserved.
- **PR #96** bumped `pyproject.toml`, profile extras' self-references, `hermes_cli/__init__.py` `_FALLBACK_VERSION` and `uv.lock` to `1.0.6` and added the Pi 2 `armv7l` fix below.
- **Pi 2 / armv7l terminal regression fix**: upstream v1.0.6 made `terminal_backends/local.py::_user_tools_first()` call `pm.user_facing.user_facing_path()`, which reaches `pm.store.current_target()` and raises `RuntimeError: unsupported architecture: armv7l` on the Pi 2. `_user_tools_first()` now catches that error and keeps the user's PATH as-is; PM has no store target for `armv7l`. Added a regression test in `tests/tools/test_local_client_path.py`.
- Fork patches retained: independent `browser-harness-hermes-compat`, Pillow 13 compatibility, the `agent.minimum_tool_context_length` floor, MQTT tool support, and the Pi 2 minimal profile (no desktop/web bundle/JS toolchain; Node 26 is not required for the Python install path).

## What changed for installs

`pip install 'hermes-agent-iot[minimal]==1.0.6'` remains the complete Python 3.13 Pi 2 install; `aiohttp` stays optional and is not installed by `[minimal]`. Upgrade in a fresh venv or rebuild the existing validation environment rather than mixing old and new browser distributions.

## Raspberry Pi 2 validation

The **published PyPI wheel** (`ef6ca122…`) was downloaded on the same physical Raspberry Pi 2 Model B Rev. 1.1 (`armv7l`, 32-bit, 921 MiB RAM, Raspbian 13 trixie, Python 3.13.5), checked against the PyPI SHA-256 above, and force-reinstalled into the existing 1.0.1 test venv:

- Install over the existing 1.0.1 environment took **5m 30s**; `hermes --version` reported `Hermes Agent v1.0.6 (2026.11.9)`.
- `pip check`: `No broken requirements found.`; `import aiohttp` check: **absent** (`aiohttp present: False`).
- One-shot remote-model turns (`qwen/qwen3.7-flash` via OpenRouter): `PI2-1.0.6-OK` in **139 s** on the first run after installation (bytecode compilation of the new wheel) and `PI2-1.0.6-OK-2` in **47 s** on the second.
- Tool-calling turn with the terminal tool: `uname -m` completed in **1.6 s** and the assistant answered `V106-TOOLS armv7l` in **45 s**.
- During pre-release validation of a locally built 1.0.6 wheel the `armv7l` `pm.store.current_target()` regression was found and fixed in PR #96 before the tag was cut; the published wheel above was then re-validated end to end.

The earlier [1.0.1 hardware validation](../README_PI2.md) (and the 1.0.0 clean-install record) remains historical; the version-specific validation for this release is the published 1.0.6 wheel above.
