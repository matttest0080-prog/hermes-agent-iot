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

Dependencies measured for armv7l at 1.0.0: with Python 3.14, 37 core deps resolve to 4 armv7l wheels, 28 pure-Python distributions and **5 that must build on the board** — Pillow, firecrawl-anydoc, httptools, psutil (all four already build on the Pi 2 today) plus **pillow-heif**, which needs libheif and has no armv7l wheel.

## Raspberry Pi 2 validation scope

**No Raspberry Pi 2 hardware test was run for `1.0.0`.** The most recent Pi 2 hardware record covers `0.22.5.post3`; the `0.23.1` record covers that release's pre-release candidate wheel only. Neither describes this release. The published wheel passed the tag run's clean-install smoke test and the PR matrix before it. No model request or gateway run was performed against this artifact, and no Pi 2 install was attempted.

See the [detailed Pi 2 record](../README_PI2.md) for what hardware testing has covered so far.
