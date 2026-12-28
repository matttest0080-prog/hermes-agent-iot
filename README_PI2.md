# Hermes Agent IoT / Raspberry Pi 2+ profile

This repository is a Pi2/IoT-oriented flavor of the upstream Hermes Agent source:

- Upstream: `https://github.com/NousResearch/hermes-agent`
- IoT fork: `https://github.com/matttest0080-prog/hermes-agent-iot`

Goal: preserve native Hermes Agent architecture and feature compatibility while making the default Raspberry Pi 2 install small enough to be practical on ARMv7 / 1GB RAM.

This profile is primarily designed for embedded-system development: always-on controllers, sensor/automation nodes, lab devices, robotics gateways, home/industrial IoT boxes, and other constrained Linux deployments where low memory use, predictable dependencies, and remote-first AI services matter more than desktop-heavy local stacks.

Raspberry Pi 2 is the minimum/baseline target for this profile, not the maximum supported device. The same lightweight install path is suitable for Pi2-class or better Linux systems such as Raspberry Pi 3/4/5, Pi Zero 2 W, ARM64 SBCs, x86 mini PCs, and VMs. On stronger hardware, you can keep the safe Pi2 defaults or opt into heavier Hermes extras after install.

This is not a separate mini-agent. The Python package path, CLI entrypoint, tools, plugins, gateway, memory, cron, MCP, ACP, and provider architecture stay intact. The Pi2 profile only changes default installation choices and default enabled tool surface.

## What is preserved

Kept as native Hermes functionality:

- `hermes` CLI entrypoint from `pyproject.toml`
- core agent loop and provider routing
- tools system and toolsets
- skills system
- persistent memory and session search
- cron scheduler
- delegation/subagents
- MCP and ACP code paths
- gateway and platform adapters
- plugins and memory provider plugins
- OpenAI-compatible endpoints, including local `llama.cpp` servers

## What is slimmed

The Pi2 profile avoids eager install/use of heavy features:

- browser automation runtime
- local Chromium/Playwright-style stacks
- image/video generation backends
- voice/STT dependencies such as faster-whisper
- TTS premium providers
- torch / sentence-transformers / chromadb by default
- dashboard/web UI extras unless explicitly requested
- messaging platform extras unless explicitly requested

The code remains present. Heavy features can be re-enabled later with `hermes tools` and the relevant Python extras.

## Install profiles

Do not confuse these package **install profiles** with Hermes **instance
profiles** managed by `hermes profile`. The former pair a PyPI dependency extra
with a packaged default config; the latter isolate running Hermes instances.

PyPI users install exactly one public extra into a virtual environment, then
apply its config without invoking pip. The current published PyPI release is
[`1.1.0`](https://pypi.org/project/hermes-agent-iot/1.1.0/); see the [1.1.0 release record](docs/release-v1.1.0.md), [1.0.7.post1 release record](docs/release-v1.0.7.post1.md), [1.0.7 release record](docs/release-v1.0.7.md), [1.0.6 release record](docs/release-v1.0.6.md), [1.0.1 release record](docs/release-v1.0.1.md) and [1.0.0 release record](docs/release-v1.0.0.md).

`1.1.0` names upstream `v1.1.0`. **This profile ships no desktop**: a Pi 2 install is the Python package only — no `apps/desktop`, no web bundle, no JS toolchain. Upstream's `engines.node >=26` also has no `linux-armv7l` build (Node 22 does), so nothing here depends on it. The Python path is unchanged and `requires-python` matches upstream (`>=3.11,<3.15`).

`1.1.0` syncs the full upstream v1.1.0 tree while preserving the fork's Pi 2 support: Python 3.11–3.13 core dependency availability, the 1.0.1 aiohttp boot fix, the v1.0.6 armv7l PATH fallback, MQTT tools, and the local-llama setup preset. It now uses official `browser-harness==0.1.16` (which requires Pillow 13.0.0); the old independent compat distribution is only for 1.0.7.post1 and earlier. Earlier source and wheel-candidate tests below record their exact versions and scope.

```bash
python3 --version  # must be >=3.11,<3.15
python3 -m venv ~/.venvs/hermes-iot
source ~/.venvs/hermes-iot/bin/activate

python -m pip install --upgrade pip
python -m pip install 'hermes-agent-iot[minimal]==1.1.0'
hermes-iot setup --profile minimal
hermes-iot profile show
python -m pip check
command -v hermes
command -v hermes-iot
```

Do not use system pip, `sudo pip`, or `--break-system-packages`. Do not install
the upstream `hermes-agent` distribution into this virtual environment because
the two distributions provide overlapping Python modules and CLI commands.

The public extras aggregate the retained internal extras: `minimal=cli+pty`,
`iot=minimal+mcp+acp+homeassistant+mqtt+sms`, `rag=iot+honcho`, and `full=all`.
The separate `dev` install profile adds developer tooling from
`requirements/pi2/dev.lock`. `full` and `dev` are not recommended on Pi2/1 GB.
If config already exists, setup leaves it untouched and prints the packaged
template path for comparison.

The PyPI wheel deliberately excludes repository-level bundled/optional skills,
optional MCP catalogs, and Desktop/TUI/Web build assets. Install from the
`pi2-lite` Git branch when those source-tree assets are needed. The `full`
PyPI extra selects broader Python dependencies; it is not a Desktop
application bundle.

The wheel also excludes the repository's non-English locale catalog. It does
not silently download missing skills, MCP catalogs, locale files, Dashboard, or
TUI assets. Use the `pi2-lite` source installer for catalog browsing/install,
localized UI, Dashboard/TUI operation, or frontend/source development.

### Klipper / Moonraker bundled plugin (opt-in)

On `pi2-lite` (and wheel builds/releases after 1.1.0), the wheel ships an opt-in bundled
`klipper` plugin (the repository-level `skills/` tree stays excluded, but this plugin and its
`klipper:klipper-print` skill are packaged with the wheel). **The published 1.1.0 wheel predates
this plugin and does not contain it**; use a source build from `pi2-lite` or wait for the next
release.
It adds read-only `klipper_status` and approval-gated `klipper_control` (pause/resume/cancel)
tools that talk only to a configured Moonraker HTTP API. It is not enabled by default:

```bash
hermes plugins enable klipper
hermes plugins config klipper   # set moonraker_url (default http://127.0.0.1:7125)
```

Optional `MOONRAKER_API_KEY` belongs in the profile's `.env` (never in the URL). Plain HTTP sends
the key unencrypted on the LAN; use a trusted network or HTTPS reverse proxy. The plugin does not
expose arbitrary G-code or firmware/config changes; control is refused in scheduled/unattended
runs. See [`plugins/klipper/README.md`](plugins/klipper/README.md) for details and the mock-server
validation scope (real-printer validation still required for your Klipper version).

### Released-wheel hardware validation: `1.1.0`

On 2026-12-28 the published 1.1.0 wheel
(`hermes_agent_iot-1.1.0-py3-none-any.whl`, 20,665,519 bytes, SHA-256
`dc9e177dd88a39e2ba8f3e50297067ea0e808a17f9cc6d502bee094c535479dc`) was
downloaded from PyPI on the same physical Raspberry Pi 2 Model B Rev. 1.1
(`armv7l`, 32-bit, 921 MiB RAM, Raspbian 13 trixie, Python 3.13.5), verified
against the PyPI hash, and force-reinstalled into the 1.1.0 validation venv:

- The venv was populated with the regenerated hashed `requirements/pi2/minimal.lock` set; published wheel reinstall took **4m 52s**. `hermes --version` reported `Hermes Agent v1.1.0 (2026.11.9)`, `browser-harness 0.1.16` was installed, `aiohttp` was absent, and `pip check` was clean.
- One-shot remote-model turns returned `PI2-1.1.0-PUBLISHED-OK` in **150 s** (first run) and `PI2-1.1.0-PUBLISHED-OK-2` in **37 s**.
- A tool-calling turn ran `uname -m` through the terminal tool in **2.1 s** and answered `V110P-TOOLS armv7l` in **41 s**.
- Pre-tag candidate validation (same 1.1.0 tree, candidate wheel SHA-256 `3e1b67e7…`, 20,665,519 bytes) had passed with dependency install 3m 32s, wheel install 5m 03s, one-shot 157 s / 36 s, terminal `uname -m` 2.5 s -> `V110-TOOLS armv7l` in 44 s.

### Previous released-wheel hardware validation: `1.0.7.post1`

On 2026-12-24 the published 1.0.7.post1 wheel
(`hermes_agent_iot-1.0.7.post1-py3-none-any.whl`, 19,486,889 bytes, SHA-256
`1d36198745d0c7ffcfd353f6e500b309156ad51a3b387f4a0843c449d5b736eb`) was
downloaded from PyPI on the same physical Raspberry Pi 2 Model B Rev. 1.1
(`armv7l`, 32-bit, 921 MiB RAM, Raspbian 13 trixie, Python 3.13.5), verified
against the PyPI hash, and force-reinstalled into the 1.0.7 validation venv:

- Install over 1.0.7 took **4m 23s**; `hermes --version` reported
  `Hermes Agent v1.0.7.post1 (2026.11.9)`; `pip check` was clean and `aiohttp`
  was absent.
- One-shot remote-model turns returned `PI2-1.0.7.POST1-OK` in **142 s** (first
  run after installation) and `PI2-1.0.7.POST1-OK-2` in **41 s**.
- A tool-calling turn ran `uname -m` through the terminal tool in **1.7 s**
  and answered `V107P1-TOOLS armv7l` in **45 s**.

### Previous released-wheel hardware validation: `1.0.7`

On 2026-12-21 the published 1.0.7 wheel
(`hermes_agent_iot-1.0.7-py3-none-any.whl`, 19,482,608 bytes, SHA-256
`7c402a74c40a08971580225f4a152d05e3c2293d5b63cd4635181442aac8735d`) was
downloaded from PyPI on the same physical Raspberry Pi 2 Model B Rev. 1.1
(`armv7l`, 32-bit, 921 MiB RAM, Raspbian 13 trixie, Python 3.13.5), verified
against the PyPI hash, and force-reinstalled into the 1.0.6 validation venv:

- Install over 1.0.6 took **4m 47s**; `hermes --version` reported
  `Hermes Agent v1.0.7 (2026.11.9)`; `pip check` was clean and `aiohttp` was
  absent.
- One-shot remote-model turns returned `PI2-1.0.7-OK` in **150 s** (first run,
  bytecode compilation) and `PI2-1.0.7-OK-2` in **45 s**.
- A tool-calling turn ran `uname -m` through the terminal tool in **1.7 s**
  and answered `V107-TOOLS armv7l` in **48 s**.

### Previous released-wheel hardware validation: `1.0.6`

On 2026-12-18 the published 1.0.6 wheel
(`hermes_agent_iot-1.0.6-py3-none-any.whl`, 19,390,668 bytes, SHA-256
`ef6ca1227d2a841d302fb0bafae45a28c864e0a8cd037de779dc10f3ca3d8428`) was
downloaded from PyPI on the same physical Raspberry Pi 2 Model B Rev. 1.1
(`armv7l`, 32-bit, 921 MiB RAM, Raspbian 13 trixie, Python 3.13.5), verified
against the PyPI hash, and force-reinstalled into the 1.0.1 validation venv:

- Install over 1.0.1 took **5m 30s**; `hermes --version` reported
  `Hermes Agent v1.0.6 (2026.11.9)`; `pip check` was clean and `aiohttp` was
  absent.
- One-shot remote-model turns returned `PI2-1.0.6-OK` in **139 s** (first run,
  bytecode compilation) and `PI2-1.0.6-OK-2` in **47 s**.
- A tool-calling turn ran `uname -m` through the terminal tool in **1.6 s**
  and answered `V106-TOOLS armv7l` in **45 s**.
- The armv7l PATH fallback in this release fixes a real v1.0.6 regression in
  `pm.user_facing.user_facing_path()`; it was caught during pre-release wheel
  validation on this Pi and fixed in PR #96 before tagging.

### Patch-release hardware validation: `1.0.1`

On 2026-12-14 the `1.0.0` test environment was upgraded in place to `1.0.1` and
`aiohttp` was **uninstalled before any run**, so the boot-path fix (PR #82) had
to stand on its own:

- `import aiohttp` → `ModuleNotFoundError`, then a one-shot turn returned
  `PI2-1.0.1-OK` in **29 s** and **21 s** on two consecutive runs (the first run
  after the upgrade took 150 s — bytecode compilation of the new wheel).
- A tool turn ran `uname -m` through the shell tool and answered
  `V101-TOOLS armv7l` in **55 s**.
- `1.0.1` therefore needs no extra install step on Python 3.13; the
  `aiohttp==3.14.5` line in the `1.0.0` record below is historical.

### Released-wheel hardware validation: `1.0.0`

On 2026-12-14 the published `1.0.0` wheel was installed and exercised on a
physical Raspberry Pi 2 Model B Rev. 1.1 (`armv7l`, 32-bit, 921 MiB RAM, Raspbian
13 trixie, Python 3.13.5, piwheels mirror configured), in a fresh virtual
environment and a fresh isolated `HERMES_HOME`:

```bash
python3 -m venv ~/hermes-v100-verify
source ~/hermes-v100-verify/bin/activate
python -m pip install 'hermes-agent-iot[minimal]==1.0.0'
python -m pip install aiohttp==3.14.5   # required on Python 3.13, see below
HERMES_HOME=~/hermes-v100-home hermes doctor
```

- Install took **656 s**. 61 of the 62 resolved distributions came from
  `cp313` `linux_armv7l` wheels; only `psutil 7.2.2` was built on the board
  (gcc 14.2 + `python3-dev`). `pillow-heif` is not a core dependency here, so
  no `libheif-dev` is needed. `pip check`: `No broken requirements found`.
- The `[minimal]` extra alone **cannot start the gateway** on Python 3.13:
  `gateway/cron_fire.py` pulls `gateway/platforms/api_server_fire_startup`,
  which imports `aiohttp` eagerly, so startup aborts with
  `RuntimeError: gateway session bootstrap control listener unavailable`
  (`Control socket startup failed ... No module named 'aiohttp'`). Adding
  `aiohttp==3.14.5` (`cp313` `linux_armv7l` wheel on piwheels) fixes it.
  `pyproject.toml` only pins `aiohttp` for `python_version >= '3.14'`, which is
  the upstream gate.
- `hermes doctor` finished in 29 s: core packages, TLS trust store and the
  virtualenv passed. Warnings only — system SQLite 3.46.1 carries the WAL-reset
  bug (Hermes falls back to `journal_mode=DELETE`), optional platform extras are
  absent, `python-multipart` is missing (dashboard only), and the isolated test
  home has no `.env`.
- One-shot turn over a remote model (`qwen/qwen3.7-flash` via OpenRouter)
  returned `PI2-OK-1.0.0` in **29 s**, including local gateway startup; a
  tool-calling turn ran `uname -m` through the shell tool and answered
  `TOOLS-OK armv7l` in **56 s**. Local-inference budget was not measured.
- Footprint: 276 MB venv, 15 MB fresh `HERMES_HOME`. A fresh install needs
  roughly 1.5 GB free before it starts.

### Historical released-wheel validation: `0.22.2.post1`

Release `0.22.2.post1` completed both the x86_64 GitHub release gates and an
exact-wheel clean-install/profile smoke test on a physical Raspberry Pi 2 Model
B Rev 1.1 (`armv7l`, 32-bit, 921 MiB RAM, Raspbian 13, Python 3.13.5). The
GitHub artifact, Pi2-tested wheel, and public PyPI download all had SHA-256
`e46b7049940f14928d0dd014f44494126faca261363e9240fa700fb84d13fd8f`. The Pi 2
install took 627 s and `pip check` was clean; a real one-shot turn returned
`PI2-OK` in 81.6 s using a remote model over SSH (the client/runtime path is
verified, not local inference). This is historical evidence for the `minimal`
profile; heavier optional extras retain their own hardware requirements.

### Unreleased source-candidate hardware test: `0.23.0.post1`

On 2026-11-13, a fresh isolated `minimal` source install was tested on a
physical Raspberry Pi 2 Model B Rev 1.1 (`armv7l`, 32-bit, 921 MiB RAM, Raspbian
13 Trixie, Python 3.13.5) using source commit
`690dc97c4bf4342d626a1cf3c7025f634aa7d262`. This is an unreleased source
candidate, not a tag or PyPI artifact. The test used a fresh virtual environment
and a separate `HERMES_HOME`:

```bash
HERMES_HOME="$HOME/.hermes-home-pi2-test" \
PIP_NO_CACHE_DIR=1 bash setup-pi2-minimal.sh --profile minimal \
  --venv "$HOME/.hermes-venv-pi2-test"
```

The installer completed; package metadata reported `0.23.0.post1`; `pip check`
reported `No broken requirements found`; core CLI imports and `hermes --help`
passed. The setup created `config.yaml` and an empty `.env` only in the isolated
test home. The hardware run exposed stale hashed Pi2 profile locks; commit
`690dc97` regenerates all profile locks and adds a regression test. No model
request or gateway run was performed, so this validates the source installer
and `minimal` CLI entrypoint only—not a model round-trip, gateway, or other
profiles. At the time of this 2026-11-13 test, the current public PyPI release was `0.22.5.post3`; `0.23.1` has since been released.

### Pre-release wheel-candidate hardware test: `0.23.1` (2026-11-16)

A sanitized candidate wheel was built from package-version commit
`22678bc6d5175d0e8a59853ef2f4e940c3abb8ba`:
`hermes_agent_iot-0.23.1-py3-none-any.whl`, SHA-256
`a54c171f419ee41c5215d0a2be9dcbcdf9a9cc6e50891cfe5f6ab7f153dac33a`.
It was installed on a physical Raspberry Pi 2 Model B Rev 1.1 (`armv7l`,
32-bit, 921 MiB RAM, Raspbian 13 Trixie, Python 3.13.5) in a fresh isolated
venv. Dependencies came from `requirements/pi2/minimal.lock` with hash checking;
the candidate wheel was installed with `--no-deps`. The installed distribution
reported `0.23.1`, and its `direct_url.json` SHA-256 matched the wheel. `pip
check`, `minimal` profile setup, core CLI imports, and `hermes --help` passed.
The profile setup wrote only to a separate `HERMES_HOME`.

At test time the candidate had not been tagged or published. It validates the
locally built candidate wheel and `minimal` profile setup, not the source
installer or the final PyPI artifact. The later published wheel has SHA-256
`ad2516e3b3eddc39e04bc7324a317be6f4f8520c8313140850520079b8729df9`; it passed
tag CI's clean-wheel smoke but was not installed on Pi 2. No model request or
gateway run was performed; other profiles and model round-trips remain
unverified. See the [0.23.1 release record](docs/release-v0.23.1.md).

The `0.23.1` PyPI release is wheel-only; no source distribution is published.
Its public PyPI provenance identifies `matttest0080-prog/hermes-agent-iot`,
workflow `publish-pypi.yml`, and environment `pypi`. See the [GitHub Release](https://github.com/matttest0080-prog/hermes-agent-iot/releases/tag/iot-v0.23.1).

Use the native-compatible installer:

```bash
bash setup-pi2-minimal.sh --profile minimal
bash setup-pi2-minimal.sh --profile iot
bash setup-pi2-minimal.sh --profile rag
bash setup-pi2-minimal.sh --profile full   # stronger edge host only
bash setup-pi2-minimal.sh --profile dev    # contributor machine
```

Backward-compatible aliases are still accepted: `core` -> `minimal`, `native` -> `iot`.

Profiles:

- `minimal`: smallest practical Hermes CLI profile. Installs package through `pip install -e .[minimal]`, writes a config that disables heavy toolsets by default.
- `iot`: minimal plus MCP/ACP/Home Assistant/MQTT/SMS extras. Still disables browser/media/messaging tool surfaces by default.
- `rag`: iot plus Honcho optional dependency and a remote-first RAG configuration. It does not install a second unpinned document/vector package list.
- `full`: broader cross-platform Hermes extras for stronger Raspberry Pi, ARM64, x86 mini PC, VM, or NAS hosts.
- `dev`: full plus test/developer tooling.

## Optional integration security posture

Pi2/minimal and IoT profiles keep risky or heavy integrations opt-in:

- `website/` is for full/dev builds and should stay npm-audit clean.
- `plugins/platforms/photon/sidecar/` is a full-profile sidecar, not a Pi2/minimal default.
- `scripts/whatsapp-bridge/` is disabled by default because it is an experimental integration with a separate security and compatibility posture. Before enabling it on a production host, review the current Baileys advisories and bridge-specific configuration, run `npm run install:unsafe-baileys` inside `scripts/whatsapp-bridge/`, and start it with `HERMES_ENABLE_EXPERIMENTAL_WHATSAPP_BRIDGE=1`.

## Recommended Pi2 source install

Use this path instead of the lightweight PyPI wheel when repository-level
skills, optional MCP catalogs, locale files, Dashboard/TUI assets, or source
development files are required:

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip build-essential cmake git

git clone --branch pi2-lite --depth 1 https://github.com/matttest0080-prog/hermes-agent-iot.git
cd hermes-agent-iot
bash setup-pi2-minimal.sh --profile minimal

source ~/.hermes-venv/bin/activate
hermes setup model
hermes
```

The PyPI wheel metadata allows Python `>=3.11,<3.15`; the source installer currently validates Python 3.11–3.13. If your Raspberry Pi OS image ships older Python, install a supported version first.

## Updating the Pi2 installation

The Pi2 installation tracks the `pi2-lite` branch and uses profile-specific
dependency sets. The examples below assume the repository was cloned into
`~/hermes-agent-iot`; if you used another clone directory, replace that path.
The `hermes` executable is installed in the Pi2 virtual environment created by
the installer. Opening the repository directory alone does **not** put it on
`PATH`; activate the environment before running any `hermes` command:

```bash
cd ~/hermes-agent-iot
source ~/.hermes-venv/bin/activate
command -v hermes
hermes --version
```

If Bash reports `hermes: command not found`, the virtual environment is not
active. Run the activation command above. If `~/.hermes-venv/bin/activate`
does not exist, complete the profile installation first:

```bash
bash setup-pi2-minimal.sh --profile minimal
source ~/.hermes-venv/bin/activate
```

### Choose the update method by install type

- **`hermes-iot` is not an updater.** It only has `setup` and `profile show`;
  `hermes-iot update` fails with `invalid choice: 'update'`.
- **Source checkout (git clone):** use `hermes update` (or the manual git
  sequence below), then rerun the profile installer.
- **PyPI wheel (`pip install hermes-agent-iot[...]`):** there is no `.git`
  checkout, so `hermes update` reports `Not a git repository — cannot check for
  updates.` Upgrade with pip instead:

```bash
source ~/.hermes-venv/bin/activate
python -m pip install --upgrade 'hermes-agent-iot[minimal]'
python -m pip check
hermes --version
```

Replace `minimal` with the installed profile (`iot`, `rag`, or `full`). A fresh
venv is recommended when changing versions.

### Source checkout updates

Preview an update with the branch explicitly selected:

```bash
# Preview only; this does not install dependencies
hermes update --check --branch pi2-lite
```

In IoT release 0.20.4 and later, the updater detects the
`hermes-agent-iot` source, installed distribution, or install-profile record
and defaults a bare `hermes update` to `pi2-lite`. Keeping the branch explicit
in automation is still recommended because it makes the intended target
auditable.

For an actual Pi2 update, pull the selected branch and rerun the same profile
installer. This preserves the intended `minimal`, `iot`, or `rag` dependency
set:

```bash
cd ~/hermes-agent-iot

# Review local changes first; do not update a dirty checkout blindly.
git status --short

# Explicitly select the Pi2 branch before fetching or merging.
git switch pi2-lite
git fetch origin pi2-lite
git merge --ff-only origin/pi2-lite

source ~/.hermes-venv/bin/activate
bash setup-pi2-minimal.sh --profile minimal

# Verify that the checkout stayed on the Pi2 branch.
test "$(git branch --show-current)" = "pi2-lite"
git status --short
```

Replace `minimal` with the profile originally installed (`iot`, `rag`, `full`,
or `dev`). If you use the Hermes updater, the profile installer must be rerun
afterwards; specifying the branch explicitly remains the safest scripted form:

```bash
hermes update --branch pi2-lite --backup
bash setup-pi2-minimal.sh --profile minimal
```

The generic updater can reinstall a broader dependency group and is therefore
not the preferred Pi2 profile update path. The IoT-aware default prevents a
bare update from switching to `main`, but production Pi2 nodes should still use
the explicit source-update sequence above and rerun their selected profile.

Before and after updating, verify the branch and installation:

```bash
git branch --show-current       # expected: pi2-lite
git status --short
git log -1 --oneline
hermes --version
hermes doctor
```

For production or always-on Pi2 nodes, stop active Hermes gateways before
updating and preserve a backup when needed. Do not run `git reset --hard` or
switch to `main` as a routine update procedure.

## Robotics applications

This fork can be used as a lightweight robot edge agent: it coordinates high-level tasks, talks to MQTT/HTTP/serial/ROS bridge layers, summarizes robot state, and connects a remote/LAN AI model to the robot controller. Keep hard real-time motor control, obstacle reflexes, and emergency-stop enforcement in an MCU or ROS controller.

Recommended split:

```text
Cloud/LAN LLM or operator UI -> Hermes Agent IoT -> MQTT/HTTP/serial bridge -> MCU/ROS controller -> robot body
```

See `ROBOTICS.md` for recommended robot architectures, MQTT topic conventions, safety limits, watchdog tasks, and next implementation steps.

## MQTT IoT tools

The native and rag profiles explicitly select the lightweight `mqtt` toolset. Other profiles and platforms do not gain publish capability merely because `MQTT_HOST` exists. Configure a broker with:

```bash
export MQTT_HOST=192.168.1.10
export MQTT_PORT=8883
# Optional:
export MQTT_USERNAME=iot-user
export MQTT_PASSWORD=secret
export MQTT_CLIENT_ID=pi2-edge  # optional prefix; Hermes appends a unique suffix
export MQTT_TLS=true
hermes tools enable mqtt
```

Available MQTT tools:

- `mqtt_publish`: publish sensor values or device commands
- `mqtt_subscribe_recent`: listen briefly for retained/new messages on a topic filter
- `mqtt_device_command`: publish a command and optionally wait for a state/ack topic

MQTT brokers do not provide history by default. `mqtt_subscribe_recent` returns retained messages and messages published while the tool is listening. A password without a username fails closed, and credentials fail closed unless TLS is enabled. For an isolated, trusted plaintext lab network only, `MQTT_ALLOW_INSECURE_CREDENTIALS=true` is the explicit override. `MQTT_CLIENT_ID` is a prefix, not a fixed ID: Hermes adds a process/random suffix so concurrent tool calls do not disconnect each other. To protect Pi2 memory, inbound messages larger than 64 KiB and messages that would push one tool response past 256 KiB of payload data are dropped and reported in the response.

Use a dedicated broker account with TLS and topic ACLs. Grant sensor topics read-only access and restrict actuator command topics to the smallest required prefix. Hard real-time and emergency-stop paths must remain in the MCU/PLC/ROS controller.

## Local llama.cpp / OpenAI-compatible model

Pi2 can connect to a local or LAN OpenAI-compatible endpoint. For example, if `llama.cpp` server is running at `http://localhost:8080/v1`, configure Hermes through:

```bash
hermes setup model
# Select: Local AI (llama.cpp / llama-server)
```

For the complete SD-card GGUF, llama-server, systemd, and remote-primary/local-fallback procedure, see [RASPBERRY_PI2_MANUAL.md](RASPBERRY_PI2_MANUAL.md).
Important: a 7B model on Raspberry Pi 2 is usually impractical because of RAM and speed. Prefer:

- a remote/OpenRouter/OpenAI-compatible provider, or
- a much smaller quantized model, or
- a stronger LAN machine running `llama.cpp` with Pi2 acting as the Hermes client.

## Context and performance defaults

Upstream Hermes keeps a 64K runtime-context floor for reliable full tool use with local/Ollama models. The Pi2 profiles lower that floor through `agent.minimum_tool_context_length` so small local models can still run in a degraded, low-tool mode:

- `config.pi2-core.yaml`: `2048` tokens for tiny local chat / minimal tools
- `config.pi2-native.yaml`: `8192` tokens for broader native workflows
- `config.pi2-rag.yaml`: `8192` tokens locally, with remote/central RAG preferred

For full Hermes tool use, coding, or shared RAG, keep using a stronger LAN/cloud model with 64K+ context. The Pi2 override is an escape hatch for constrained local inference, not a claim that 2K can carry the complete Hermes tool surface.

## Memory and RAG posture

Default Pi2 memory:

- built-in Hermes memory
- session search
- SQLite/FTS-style lightweight local state

Optional RAG:

```bash
bash setup-pi2-minimal.sh --profile rag
```

The RAG profile intentionally avoids installing `torch`, `sentence-transformers`, `chromadb`, `sqlite-vec`, or a second unpinned document-helper list. For Pi2, use built-in SQLite/FTS memory plus remote embeddings or cloud memory providers. The IoT branch also uses plain `uvicorn` instead of `uvicorn[standard]` to avoid `uvloop` source builds on ARMv7. Run local embeddings/vector indexing only on a stronger central node.

## Multi-Pi2 shared memory / RAG architecture

For multiple Raspberry Pi 2 nodes, use the Pi2 devices as lightweight Hermes clients and put shared memory/RAG on a stronger central node. Do not run a full local embedding/vector stack on every Pi2.

Recommended layout:

```text
Pi2 kitchen ┐
Pi2 lab     ├── HTTP/LAN API ──> shared memory/RAG server
Pi2 garage  ┘                    ├── SQLite/Postgres memory store
                                  ├── embedding provider or LAN embedding model
                                  └── Qdrant/Chroma/pgvector vector index
```

Pi2 nodes should:

- run Hermes Agent with the core/native/rag Pi2 profile
- keep local short-term/session state lightweight
- send memory writes, document ingests, and RAG queries to the central API
- avoid local `torch`, `sentence-transformers`, and `chromadb`

The central node can be an x86 mini PC, NAS, Pi 4/5, VM, or cloud host. It should own embedding, vector indexing, deduplication, backups, and cross-device memory policy.

Use metadata on every shared memory/RAG item so nodes do not pollute one another's context:

```json
{
  "device_id": "pi2-kitchen",
  "scope": "global|device|room|user",
  "source": "conversation|note|sensor|manual",
  "created_at": "2026-06-25T00:00:00Z"
}
```

First implementation recommendation:

- start with a tiny central HTTP service backed by SQLite FTS5 for keyword search
- add remote embeddings and Qdrant/pgvector later only if semantic search is needed
- never mount one writable SQLite database over NFS/Samba for many Pi2 nodes; use an API or per-device local DBs that sync into the central server

## Config templates

Installer templates live in:

```text
templates/config.pi2-core.yaml
templates/config.pi2-native.yaml
templates/config.pi2-rag.yaml
```

The installer copies one to `~/.hermes/config.yaml` only if that file does not already exist. Existing configs are not overwritten.

## Re-enabling features later

Use native Hermes controls:

```bash
hermes tools
hermes tools list
hermes tools enable browser
hermes tools enable image_gen
hermes config edit
```

Then install any missing extra dependencies shown by the feature/tool.

## Verification

After installation:

```bash
source ~/.hermes-venv/bin/activate
hermes --help
python -m py_compile cli.py run_agent.py model_tools.py toolsets.py
python - <<'PY'
from toolsets import resolve_toolset
print('hermes-cli tools:', len(resolve_toolset('hermes-cli')))
print('file tools:', resolve_toolset('file'))
PY
```

## License and Attribution

Hermes Agent IoT is derived from [NousResearch/hermes-agent](https://github.com/NousResearch/hermes-agent) and follows this repository's [MIT License](LICENSE), preserving upstream copyright and attribution. Upstream Hermes Agent is built by [Nous Research](https://nousresearch.com); Hermes Agent IoT is an independent fork maintained by [matttest0080-prog](https://github.com/matttest0080-prog).

## Design rule

Allowed Pi2 slimming:

- default-off toolsets
- optional extras
- lazy imports/lazy install
- profile-specific config
- documentation of heavy paths

Avoided:

- deleting core modules
- patching source during install
- removing toolset definitions
- forking config schema
- hard-coding Pi2-only behavior into generic runtime paths
