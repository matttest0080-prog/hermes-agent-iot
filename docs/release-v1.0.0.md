# Hermes Agent IoT 1.0.0 release record

## Published artifact

- Package: [`hermes-agent-iot 1.0.0`](https://pypi.org/project/hermes-agent-iot/1.0.0/).
- Annotated tag: [`iot-v1.0.0`](https://github.com/matttest0080-prog/hermes-agent-iot/releases/tag/iot-v1.0.0), targeting merge commit `3ace4a7ee23abb351f420a4ed440f1edb5f659ca` (PR #80, on top of the v1.0.0 sync in PR #77).
- Tag publisher: [GitHub Actions run 48748952831](https://github.com/matttest0080-prog/hermes-agent-iot/actions/runs/48748952831), succeeded on 2026-12-11.
- Published file: `hermes_agent_iot-1.0.0-py3-none-any.whl` (wheel-only; no sdist), 18,494,990 bytes.
- PyPI upload time: `2026-12-11T09:03:18.765911Z`.
- SHA-256: `872acc4eb0ffbe346b1f2fbcf426e24a9acc275b39d4c55d386e01478b4ebd24`.
- `requires-python`: `>=3.11,<3.15` — the same range as upstream.

The version names the upstream release this tree follows: **upstream `v1.0.0` (The Olympus Release, `2e0157dd930767521e3f9ed1a7f61a7b59a0576d`) plus the fork's patches**. It is not upstream's own build.

The tag run verified ancestry, passed the release-focused suite, built and sanitized the wheel, passed `twine check --strict`, ran the clean-wheel smoke test against the tag, then published through the protected `pypi` environment.

## What this release contains

- Upstream `v1.0.0` sync (PR #77): 4,716 commits and 83 conflicts resolved. The IoT patches followed upstream's module moves (`toolsets.py` → `tools/toolsets.py`, `tools/environments/local.py` → `terminal_backends/local.py`); the `qqbot` platform is gone upstream; the plugin catalog was taken from upstream wholesale and re-validated.
- CI adapted to this repo's hosted runners, which is where most of the sync's follow-up work landed:
  - test workers matched to 4 vCPU (24 pooled workers starved every batch and produced 450 spurious "crashed" files per shard);
  - per-file test isolation restored (`HERMES_TEST_POOLED=0` — pooled workers leaked module state across files, which showed up as six unrelated tests failing only inside a batch);
  - every Blacksmith runner and `useblacksmith/*` action mapped to GitHub-hosted equivalents, and larger-runner labels replaced with images this repo can schedule;
  - the upstream E2E lanes (`e2e`, `e2e-upgrade`, desktop core) put behind `IOT_RUN_UPSTREAM_E2E`, matching the fork's existing opt-in policy.
- Fork behaviour carried across the refactor: the Pi 2 local-llama flow, and the compression context floor, which reads `agent.minimum_tool_context_length` (2048 on the Pi 2 profile) instead of upstream's fixed 64K.
- `requirements/pi2/*.lock` regenerated against the merged `pyproject.toml` (ty 1.1.0 and the rest of upstream's pins).
- Version bump (PR #79): `pyproject.toml`, `hermes_cli/__init__.py` `_FALLBACK_VERSION`, `uv.lock`.

## What the Pi 2 profile does not include

Upstream v1.0.0 is the desktop release, and this fork's Pi 2 profile installs **no desktop surface**: no `apps/desktop`, no web bundle, no JS toolchain. Upstream's `engines.node >=26` is also not shippable to this board — Node 26 publishes no `linux-armv7l` build (Node 22 does). The Python package path is unaffected: `pip install 'hermes-agent-iot[minimal]==1.0.0'` is the Pi 2 install, and `requires-python` matches upstream.

Dependencies measured on the board at 1.0.0 (Raspbian 13 trixie, `armv7l`, Python 3.13.5, piwheels mirror configured): the `[minimal]` profile resolves to 62 distributions, **61 of which have `cp313` `linux_armv7l` wheels on piwheels** (Pillow 13.0.0, httptools 0.8.0 and firecrawl-anydoc 0.2.4 included). Only **psutil 7.2.2** builds from source, which gcc 14.2 + `python3-dev` handle in about a minute. `pillow-heif` is deliberately **not** a core dependency in this fork, so no `libheif-dev` is needed.

One exception `1.0.0` did not cover: on Python 3.13 the `[minimal]` extra does **not** install `aiohttp`, but that wheel's gateway imported it eagerly through `gateway/cron_fire.py` → `gateway/platforms/api_server_fire_startup`, so the control socket aborted with `Control socket startup failed ... No module named 'aiohttp'` and every gateway-backed command failed. The workaround for this version was `python -m pip install aiohttp==3.14.5` (a `cp313` `linux_armv7l` wheel exists on piwheels). **Fixed in `1.0.1`** (PR #82): the import moved to the handler, so no extra package is needed — see the [1.0.1 release record](release-v1.0.1.md).

## Raspberry Pi 2 validation record

The published wheel was installed and exercised on physical hardware on 2026-12-14: Raspberry Pi 2 Model B Rev. 1.1 (`armv7l`, 32-bit, 921 MiB RAM, Raspbian 13 trixie, Python 3.13.5).

- Fresh venv, `python -m pip install 'hermes-agent-iot[minimal]==1.0.0'`: succeeded in **656 s**; `pip check` reported `No broken requirements found`; the only source build was `psutil 7.2.2`.
- The `[minimal]` extra alone could not start the gateway on this version: `Control socket startup failed ... No module named 'aiohttp'` (see the dependency note above). That gap was closed in `1.0.1`.
- `hermes doctor`: 29 s; core packages, TLS trust store and virtualenv OK. Warnings: system SQLite 3.46.1 has the WAL-reset bug (Hermes falls back to `journal_mode=DELETE`), optional platforms absent, `python-multipart` missing (dashboard only), no `.env` in the isolated test home.
- One-shot turn over OpenRouter (`qwen/qwen3.7-flash`): returned `PI2-OK-1.0.0` in **29 s**, including local gateway startup.
- Tool-calling turn: the shell tool ran `uname -m` and the agent answered `TOOLS-OK armv7l` in **56 s**.
- Install footprint: 276 MB venv, 15 MB fresh `HERMES_HOME`; a fresh install needs roughly 1.5 GB free (the board only had 866 MB free until ~2.3 GB of old validation trees and the pip cache were reclaimed).

No local-inference budget was measured for this release; the model requests above used a remote provider, so the client/runtime path on the board is what this validates.

See the [detailed Pi 2 record](../README_PI2.md) for what hardware testing has covered so far.
