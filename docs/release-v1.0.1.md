# Hermes Agent IoT 1.0.1 release record

## Published artifact

- Package: [`hermes-agent-iot 1.0.1`](https://pypi.org/project/hermes-agent-iot/1.0.1/).
- Annotated tag: [`iot-v1.0.1`](https://github.com/matttest0080-prog/hermes-agent-iot/releases/tag/iot-v1.0.1) (tag object `a301f053`), targeting merge commit `74a348b0552574a44c4cd98f6b6e193a1d7dfd9e` (PR #84, on top of the 1.0.0 release and the PR #82/#83 merges).
- Tag publisher: [GitHub Actions run 49205081038](https://github.com/matttest0080-prog/hermes-agent-iot/actions/runs/49205081038), succeeded on 2026-12-14.
- Published file: `hermes_agent_iot-1.0.1-py3-none-any.whl` (wheel-only; no sdist), 18,495,464 bytes.
- PyPI upload time: `2026-12-14T03:28:48.719416Z`.
- SHA-256: `fb4ce03d390b740d70cc03b521a30bb7a5d3bbc4fcbe89efb095b5f9060863a6`.
- `requires-python`: `>=3.11,<3.15` — the same range as upstream.

The version names the upstream release this tree follows: **upstream `v1.0.0` (The Olympus Release, `2e0157dd`) plus the fork's patches**. It is not upstream's own build.

## What this release contains

- The only code change since `iot-v1.0.0` is **PR #82** (`63a2f882`): the gateway's boot path no longer imports `aiohttp`. `gateway/run_bootstrap.py` imports `gateway/cron_fire.py` while starting the control socket, and `cron_fire` imported `gateway/platforms/api_server_fire_startup.py`, which pulled `aiohttp` in at module scope. The base environment only pins `aiohttp` for `python_version >= '3.14'` (upstream's marker), so on Python 3.13 a `[minimal]` install aborted startup with `Control socket startup failed ... No module named 'aiohttp'` (surfacing as the misleading `gateway session bootstrap control listener unavailable`). The webhook response builder now imports `aiohttp` where it runs, and the type reference lives under `TYPE_CHECKING`.
- **PR #83** (`be3c526e`) added the 1.0.0 hardware record, corrected the armv7l dependency table and documented the workaround that `1.0.0` needed.
- **PR #84** (`74a348b0`) bumped `pyproject.toml`, `hermes_cli/__init__.py` `_FALLBACK_VERSION`, the profile extras' self-references and `uv.lock` to `1.0.1`.
- No dependency pins changed; `requirements/pi2/*.lock` are untouched.

## What changed for installs

`1.0.0` needed a manual `python -m pip install aiohttp==3.14.5` on Python 3.13 before any gateway-backed command would run. **`1.0.1` does not**: `pip install 'hermes-agent-iot[minimal]==1.0.1'` is the complete Pi 2 install again. `aiohttp` remains an optional dependency of the api_server webhook surface, exactly as upstream intended.

## Raspberry Pi 2 validation

The published `1.0.1` wheel was exercised on the same physical Raspberry Pi 2 Model B Rev. 1.1 (`armv7l`, 32-bit, 921 MiB RAM, Raspbian 13 trixie, Python 3.13.5) on 2026-12-14, by upgrading the 1.0.0 test venv in place and then **uninstalling `aiohttp` entirely** before running anything:

- `import aiohttp` → `ModuleNotFoundError`, so nothing in the run could reach it.
- One-shot turn over a remote model (`qwen/qwen3.7-flash` via OpenRouter): `PI2-1.0.1-OK` in **29 s** and **21 s** on two consecutive runs. The first run after the upgrade took 150 s, which is bytecode compilation of the new wheel rather than gateway work.
- Tool-calling turn: the shell tool ran `uname -m` and the agent answered `V101-TOOLS armv7l` in **55 s**.
- The 1.0.0 hardware record (install 656 s, `hermes doctor` 29 s, 276 MB venv, 61 of 62 dependencies from `cp313` `linux_armv7l` wheels) still describes this profile; only the boot-path defect changed.

See the [detailed Pi 2 record](../README_PI2.md) for the full hardware history.
