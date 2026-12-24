# Hermes Agent IoT 1.0.7.post1 release record

## Published artifact

- Package: [`hermes-agent-iot 1.0.7.post1`](https://pypi.org/project/hermes-agent-iot/1.0.7.post1/).
- Annotated tag: [`iot-v1.0.7.post1`](https://github.com/matttest0080-prog/hermes-agent-iot/releases/tag/iot-v1.0.7.post1) (tag object `45efc771`), targeting merge commit `890c92d75c3f1d8682e015e85ad854f45b7e3924` (PR #109, on top of the v1.1.0 security backports in PR #108).
- Tag publisher: [GitHub Actions run 51535643649](https://github.com/matttest0080-prog/hermes-agent-iot/actions/runs/51535643649), succeeded on 2026-12-24.
- Published file: `hermes_agent_iot-1.0.7.post1-py3-none-any.whl` (wheel-only; no sdist), 19,486,889 bytes.
- PyPI upload time: `2026-12-24T07:33:32.411206Z`.
- SHA-256: `1d36198745d0c7ffcfd353f6e500b309156ad51a3b387f4a0843c449d5b736eb`.
- `requires-python`: `>=3.11,<3.15` — the same range as upstream.

The version follows the same upstream tree as `1.0.7`: **upstream `v1.0.7`** plus the fork's patches and selected v1.1.0 security backports. It is not upstream's own build.

## What this release contains

- **PR #108** backported the v1.1.0 security fixes that are self-contained on the v1.0.7 tree:
  - **#174175** — gated dashboard checks the external `Origin` on signed-in browser writes, preventing cross-origin writes.
  - **#172240** — shared profiles start without carrying the sender's approval grants/permissions.
  - Stabilized the upstream `test_journey_compress_restart_fifo` journey test so a loaded CI runner keeping one extra pressure turn does not fail the run.
- **PR #109** bumped `pyproject.toml`, profile extras' self-references, `hermes_cli/__init__.py` `_FALLBACK_VERSION` and `uv.lock` to `1.0.7.post1`.
- Most other v1.1.0 security changes were already present in v1.0.7 (terminal secret isolation, credential redirect/host checks, dashboard one-use link, git review option handling, Docker home-mount restriction, A2A/proxy token checks). The remaining v1.1.0 features (per-tool approval policy, revoked skill list, browser_exec approval, NeMo Relay 1.x, Python Plugin SDK guard) depend on v1.1.0 architecture and are deferred to a full upstream sync.

## What changed for installs

`pip install 'hermes-agent-iot[minimal]==1.0.7.post1'` remains the Python 3.13 Pi 2 install; `aiohttp` is still not installed by `[minimal]`. A fresh venv is recommended when changing versions.

## Raspberry Pi 2 validation

The **published PyPI wheel** (`1d361987…`) was downloaded on the same physical Raspberry Pi 2 Model B Rev. 1.1 (`armv7l`, 32-bit, 921 MiB RAM, Raspbian 13 trixie, Python 3.13.5), checked against the PyPI SHA-256 above, and force-reinstalled into the existing 1.0.7 test venv:

- Install over the existing 1.0.7 environment took **4m 23s**; `hermes --version` reported `Hermes Agent v1.0.7.post1 (2026.11.9)`.
- `pip check`: `No broken requirements found.`; `import aiohttp` check: **absent** (`aiohttp present: False`).
- One-shot remote-model turns (`qwen/qwen3.7-flash` via OpenRouter): `PI2-1.0.7.POST1-OK` in **142 s** on the first run after installation, and `PI2-1.0.7.POST1-OK-2` in **41 s** on the second.
- Tool-calling turn with the terminal tool: `uname -m` completed in **1.7 s** and the assistant answered `V107P1-TOOLS armv7l` in **45 s**.

The earlier [1.0.7 validation record](release-v1.0.7.md), [1.0.6 record](release-v1.0.6.md), [1.0.1 record](release-v1.0.1.md) and [1.0.0 record](release-v1.0.0.md) remain historical; the version-specific validation for this release is the published 1.0.7.post1 wheel above.
