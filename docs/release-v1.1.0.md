# Hermes Agent IoT 1.1.0 release record

## Published artifact

- Package: [`hermes-agent-iot 1.1.0`](https://pypi.org/project/hermes-agent-iot/1.1.0/).
- Annotated tag: [`iot-v1.1.0`](https://github.com/matttest0080-prog/hermes-agent-iot/releases/tag/iot-v1.1.0) (tag object `14eef238`), targeting merge commit `705505dfb47305b009bec7a33b3b078f3d9869f9` (PR #111 code sync + PR #112 catalog sync).
- Tag publisher: [GitHub Actions run 52224013097](https://github.com/matttest0080-prog/hermes-agent-iot/actions/runs/52224013097), succeeded on 2026-12-28.
- Published file: `hermes_agent_iot-1.1.0-py3-none-any.whl` (wheel-only; no sdist), 20,665,519 bytes.
- PyPI upload time: `2026-12-28T04:31:39.734211Z`.
- SHA-256: `dc9e177dd88a39e2ba8f3e50297067ea0e808a17f9cc6d502bee094c535479dc`.
- `requires-python`: `>=3.11,<3.15` — the same range as upstream.

## What this release contains

- **Full upstream `v1.1.0` sync** (PR #111): 4,150 non-merge commits / 7,388 files from upstream `v1.1.0` (upstream tag `064c0c9df2`), including the Python Plugin SDK beta (`hermes_sdk`), computer-use multi-step planning, voice chat providers, new model catalog entries, tool allow/ask/deny policy, terminal secret isolation, dashboard one-use link, `hermes proxy` token requirement, Docker workspace restriction, and revoked-skills / skills.sh / ClawHub removal.
- **Plugin catalog sync** (PR #112): 380 `plugin-catalog/*.yaml` entries from upstream `v1.1.0`, kept in a separate data-only PR for the catalog admission gate. Three entries were held back from the update because upstream state does not validate against this release:
  - `hermes-recruiter` 0.1.7 requires `pypdf>=5,<7`, conflicting with the security-pinned `pypdf 7.2.0`;
  - `honcho` 1.3.3 requires `honcho-ai>=2.5`, while the Pi 2 `rag` profile keeps `honcho-ai 2.2.0`;
  - `pollinations` 2.0.0 pins commit `0604483b...`, which is no longer a commit object in the upstream repository (same state on upstream `main`).
- **Fork preservation**:
  - Python 3.11–3.13 Pi 2 support: upstream's new `python_version >= '3.14'` gates were removed from dependencies needed on Pi 2; `requires-python` remains `>=3.11,<3.15`.
  - Pi 2 profile remains Python-only (no Desktop/JS toolchain); local-llama setup preset, MQTT tool, `minimum_tool_context_length` floor, and the armv7l terminal PATH fallback remain.
  - **Browser engine**: upstream `browser-harness 0.1.16` now requires Pillow 13.0.0, so the fork uses the official registry package directly; the old independent `browser-harness-hermes-compat` compatibility build is retained only for historical releases up to 1.0.7.post1.
  - Hosted-runner CI, manual-only `install-e2e.yml` triggers, opt-in upstream E2E (`IOT_RUN_UPSTREAM_E2E`), 14-day dependency age gates, and fork security overrides (minimatch compat, semver, axios, sanitize-html, parse5, etc.) preserved.
- **Security/lock refresh**: `pypdf 7.2.0`, `transformers 5.27.1` (with `huggingface-hub 2.8.0` for the trace-upload extra), `browser-harness 0.1.16`; Electron 44.12.1, rolldown 1.3.4, axios 1.22.0, parse5 8.1.1, postcss-selector-parser 7.2.1, sanitize-html 2.18.2. Pillow 13.0.0 has a new OSV advisory (GHSA-rr9w-vmjp-9cg9) with no patched release yet; it is tracked in `osv-scanner.toml` with an expiry.
- Library locks regenerated: `uv.lock`, `pnpm-lock.yaml`, `requirements/pi2/*.lock`, `nix/pnpm-deps-hash`.

## Raspberry Pi 2 validation

The **published PyPI wheel** (`dc9e177d…`) was downloaded on the same physical Raspberry Pi 2 Model B Rev. 1.1 (`armv7l`, 32-bit, 921 MiB RAM, Raspbian 13 trixie, Python 3.13.5), checked against the PyPI SHA-256 above, and force-reinstalled into the 1.1.0 validation venv (which was populated with the regenerated hashed `requirements/pi2/minimal.lock` dependency set; earlier local release-candidate wheel validation also passed with the same 1.1.0 tree):

- Published wheel reinstall took **4m 52s**; `hermes --version` reported `Hermes Agent v1.1.0 (2026.11.9)`. `browser-harness 0.1.16` was installed, `aiohttp` was absent, and `pip check` reported `No broken requirements found.`
- One-shot remote-model turns (`qwen/qwen3.7-flash` via OpenRouter): `PI2-1.1.0-PUBLISHED-OK` in **150 s** on the first run and `PI2-1.1.0-PUBLISHED-OK-2` in **37 s** on the second.
- Tool-calling turn: terminal `uname -m` completed in **2.1 s**, and the assistant answered `V110P-TOOLS armv7l` in **41 s**.
- Release-candidate pre-tag validation used `requirements/pi2/minimal.lock` install (3m 32s), candidate wheel install (5m 03s), one-shot turns 157 s / 36 s, and terminal `uname -m` 2.5 s -> `V110-TOOLS armv7l` in 44 s.
