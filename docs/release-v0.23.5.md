# Hermes Agent IoT 0.23.5 release record

## Published artifact

- Package: [`hermes-agent-iot 0.23.5`](https://pypi.org/project/hermes-agent-iot/0.23.5/).
- Annotated tag: [`iot-v0.23.5`](https://github.com/matttest0080-prog/hermes-agent-iot/releases/tag/iot-v0.23.5), targeting merge commit `657c68bee9d52e4a18cd50c5dce2fe85639d2253` (PR #71).
- Tag publisher: [GitHub Actions run 47783491307](https://github.com/matttest0080-prog/hermes-agent-iot/actions/runs/47783491307), succeeded on 2026-12-07.
- Published file: `hermes_agent_iot-0.23.5-py3-none-any.whl` (wheel-only; no sdist), 17,865,247 bytes.
- PyPI upload time: `2026-12-07T08:55:13.031222Z`.
- SHA-256: `439c902cf272373b8cba9415f9620fbb1ad7d177fafd59bff57eaa415d6813ac`.

The version names the upstream tag this tree follows: **upstream `v0.23.5` (`a428f5344f`) plus the fork's patches**. It is not upstream's own build.

The tag run verified ancestry, passed the release-focused suite (11 files, 105 tests), built and sanitized the wheel, passed `twine check --strict`, ran the clean-wheel smoke test against the tag, then published through the protected `pypi` environment.

## What this release contains

- Upstream `v0.23.5`: 2,420 commits, 2,220 files. New `persistence/` backend (the old session store and `hermes_state_reconcile.py` are removed), `utils.py` split into a `utils/` package, `route_binding`'s fallback swap rewritten, new plugin API surfaces, OSC 7577 resume, background chat compaction.
- Four OSV advisory waves (published 2026-12-01 → 12-07). Patched releases adopted for cross-spawn, glob, react-router, minimatch, ws, semver, dompurify, websocket-driver, http-proxy-middleware, terser and filelock.
- `tar` stays at 7.5.24 and `glob` 7.2.3 stays for rimraf 2.6.3. Both are recorded as narrow, dated ignores in `osv-scanner.toml` (re-check 2027-06-30) because the fixes (`tar` 8.0.x, `glob` 14.0.6) break the current consumers, measured locally: `node-gyp install` raises `TypeError: extract needs input or file`, and rimraf's pattern expansion crashes.
- Fork behaviour carried across the upstream refactor: the Pi 2 local-llama flow, and the fallback entry `context_length` pin with its tool-loop floor and transactional swap.

## Raspberry Pi 2 validation scope

**No Raspberry Pi 2 hardware test was run for `0.23.5`.** The 2026-11-16 Pi 2 record covers the pre-release `0.23.1` candidate wheel only; it does not describe this release. The published wheel passed the tag run's clean-install smoke test in CI (`scripts/ci/smoke_release_wheel.py`) and, before that, the full PR matrix (Python 8 shards, Windows including arm64, macOS lanes, four desktop bundles, `nix flake check`, `pnpm deps hash`, repository guards). No model request or gateway run was performed against this artifact, and no Pi 2 install was attempted.

See the [detailed Pi 2 record](../README_PI2.md) for what hardware testing has covered so far.
