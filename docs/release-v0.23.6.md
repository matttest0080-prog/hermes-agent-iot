# Hermes Agent IoT 0.23.6 release record

## Published artifact

- Package: [`hermes-agent-iot 0.23.6`](https://pypi.org/project/hermes-agent-iot/0.23.6/).
- Annotated tag: [`iot-v0.23.6`](https://github.com/matttest0080-prog/hermes-agent-iot/releases/tag/iot-v0.23.6), targeting merge commit `575b243fb191a671e92cb33f899ae7a6a4e5ab02` (PR #76).
- Tag publisher: [GitHub Actions run 48510556716](https://github.com/matttest0080-prog/hermes-agent-iot/actions/runs/48510556716), succeeded on 2026-12-10.
- Published file: `hermes_agent_iot-0.23.6-py3-none-any.whl` (wheel-only; no sdist), 18,021,850 bytes.
- PyPI upload time: `2026-12-10T09:15:56.841074Z`.
- SHA-256: `a7f91c9897d2e55240fb4b3e06f463919221b7b77fc20282d4a3042d2e1dba3a`.

The version names the upstream tag this tree follows: **upstream `v0.23.6` (`a6d60eda2aa6d0bf59189a79647ca8e35600a141`) plus the fork's patches**. It is not upstream's own build.

The tag run verified ancestry, passed the release-focused suite, built and sanitized the wheel, passed `twine check --strict`, ran the clean-wheel smoke test against the tag, then published through the protected `pypi` environment.

## What this release contains

- Upstream `v0.23.6`: 2,545 commits, 14 conflicts resolved against the fork. The IoT patches followed upstream's module moves — `toolsets.py` → `tools/toolsets.py`, `tools/environments/local.py` → `terminal_backends/local.py` — and the removal of the `qqbot` platform. Code-health ratchet 14 blocking → 0; the plugin catalog is byte-identical to the base tree.
- OSV remediation on top of that sync (PR #75): `css-what` 6.2.2 → 8.1.0 for GHSA-2xp8-p559-r942 / GHSA-4x64-245j-54h4 / GHSA-9j36-46c5-8qff (CVE-2026-141399 / -141400 / -141401), overridden in both the website and the photon sidecar lockfiles. css-what 8.x is ESM-only, so the sidecar now declares `engines.node >=20.19`; both `.npmrc` files carry a dated `min-release-age-exclude[]=css-what` entry (remove after 2026-12-23).
- Fork behaviour carried across the upstream refactor: the Pi 2 local-llama flow, and the fallback entry `context_length` pin with its tool-loop floor and transactional swap.

## Raspberry Pi 2 validation scope

**No Raspberry Pi 2 hardware test was run for `0.23.6`.** The most recent Pi 2 hardware record covers `0.22.5.post3`; the `0.23.1` record covers that release's pre-release candidate wheel only. Neither describes this release. The published wheel passed the tag run's clean-install smoke test in CI (`scripts/ci/smoke_release_wheel.py`) and the PR matrix before it. No model request or gateway run was performed against this artifact, and no Pi 2 install was attempted.

See the [detailed Pi 2 record](../README_PI2.md) for what hardware testing has covered so far.
