<p align="center">
  <img src="assets/banner.png" alt="Hermes Agent IoT" width="100%">
</p>

# Hermes Agent IoT

> Lightweight Hermes Agent for Raspberry Pi 2 / ARMv7, MQTT, Home Assistant, robotics, and low-resource edge AI.

<p align="center">
  <a href="https://pypi.org/project/hermes-agent-iot/"><img src="https://img.shields.io/badge/PyPI-hermes--agent--iot-blue?style=for-the-badge" alt="PyPI"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="License: MIT"></a>
  <a href="https://github.com/NousResearch/hermes-agent"><img src="https://img.shields.io/badge/Upstream-NousResearch%2Fhermes--agent-blueviolet?style=for-the-badge" alt="Upstream Hermes Agent"></a>
  <a href="README_PI2.md"><img src="https://img.shields.io/badge/Raspberry%20Pi%202-ARMv7-C51A4A?style=for-the-badge&logo=raspberrypi&logoColor=white" alt="Raspberry Pi 2"></a>
</p>

Hermes Agent IoT is an IoT/robotics-focused fork of [NousResearch/hermes-agent](https://github.com/NousResearch/hermes-agent). The maintained `pi2-lite` branch focuses on constrained Raspberry Pi and edge deployments while preserving the upstream Hermes Agent runtime and ecosystem.

> **版本與升級注意事項：** [`1.1.0` 已正式發布 PyPI](https://pypi.org/project/hermes-agent-iot/1.1.0/)（= full upstream `v1.1.0` 同步＋fork Pi 2 修補），release tag 為 [`iot-v1.1.0`](https://github.com/matttest0080-prog/hermes-agent-iot/releases/tag/iot-v1.1.0)；[正式產物與驗收紀錄](docs/release-v1.1.0.md)列出 tag CI、wheel 雜湊與 Pi 2 實機驗收結果。此版改用官方 `browser-harness==0.1.16`（已要求 Pillow 13.0.0），不再需要舊獨立 `browser-harness-hermes-compat`；舊版 1.0.7.post1 仍保留其歷史紀錄。升級建議使用**全新 venv**，不要混裝舊 1.0.x 環境中的相容 distribution；見 [相容性與遷移說明](docs/browser-harness-compat.md)。

## 相關影片

- [YouTube Shorts](https://www.youtube.com/shorts/8Nqv4ri6gH8)

## Why Hermes Agent IoT?

- **Raspberry Pi 2 / ARMv7:** verified low-resource installation path for 1 GB-class hardware.
- **IoT profiles:** dependency profiles for MQTT, Home Assistant, MCP/ACP, and remote-first RAG.
- **3D printing / Klipper (opt-in):** bundled `klipper` plugin with Moonraker status, approval-gated pause/resume/cancel tools, and a `klipper:klipper-print` skill — see [`plugins/klipper/README.md`](plugins/klipper/README.md). Included from `pi2-lite` and wheel builds after 1.1.0; the published 1.1.0 wheel predates it.
- **Edge-first deployment:** keep heavy AI inference remote while the Raspberry Pi handles agent orchestration and device integration.
- **Robotics direction:** foundation for GPIO, I2C, PWM, sensors, actuators, and robotics skills.
- **Upstream-aware:** IoT and ARMv7 compatibility changes are reviewed separately from fast-moving upstream development.

## Quick Start — Raspberry Pi 2

Hermes Agent IoT requires Python `>=3.11,<3.15`. Install it in a virtual environment:

```bash
python3 --version
python3 -m venv ~/.venvs/hermes-iot-1.1.0
source ~/.venvs/hermes-iot-1.1.0/bin/activate
python -m pip install --upgrade pip
python -m pip install 'hermes-agent-iot[minimal]==1.1.0'
python -m pip check

hermes-iot setup --profile minimal
hermes-iot profile show
hermes setup model
hermes
```

> Do not use system pip, `sudo pip`, or `--break-system-packages`.

### Pi 2B 已回報：Gateway 連線失敗（原因待確認）

在 `0.22.5.post3` 的 Pi 2B 環境曾回報：

```text
Error: Gateway connection failed; no local fallback
```

**目前尚未重現原錯誤、根因未確認，不能視為已修復。** 使用者已確認啟用 `~/.venvs/hermes-iot-0.22.5`。後續唯讀診斷中，既有 gateway 回報 `ready`，本機 API TCP 可連，且一次 WebSocket 握手成功；這只代表當次連線，不等於原 CLI 啟動流程、指定 profile、冷啟動或長期連線已驗收。診斷沒有送模型請求、建立對話、重啟服務或修改設定。

此訊息表示 CLI 未完成 gateway 連線流程，且沒有轉為 local fallback；**不能僅憑訊息判定 gateway 未啟動或 venv 損壞**。先保留錯誤現場，不要為繞過錯誤強制 fallback、刪除 PID／lock 檔、重裝套件或反覆重啟服務。

回報時請提供：

```bash
printf 'VIRTUAL_ENV=%s\n' "${VIRTUAL_ENV:-<not activated>}"
command -v hermes
python -c 'import sys; from importlib.metadata import version; print(sys.executable); print(version("hermes-agent-iot"))'
```

另附**實際觸發錯誤的完整啟動指令與錯誤輸出**；若有 `-p` 等 profile 參數，請保留同一 profile 排查，不要任意切換 `HERMES_HOME` 或混用新舊 venv。若設定過 `HERMES_TUI_GATEWAY_URL`，只回報是否設定及已遮蔽憑證的目標；請勿貼出 `.env`、API key、token 或含憑證的 URL。單次握手成功不能取代原指令的重現與根因分析。

#### 復原方式：依狀態擇一，不是已證實的根因修復

先保留原錯誤輸出，確認使用同一 venv／profile。若命令指向舊環境，可重新啟用新版並清除 shell 的命令快取；不需要先重裝：

```bash
source ~/.venvs/hermes-iot-0.22.5/bin/activate
hash -r
command -v hermes

hermes_cmd=(hermes)  # 僅適用於原本沒有 -p 的 default profile
# 若原指令有 -p，改用：hermes_cmd=(hermes -p your-original-profile)
# 保留原有 HERMES_HOME，不要重設到另一個 home。
"${hermes_cmd[@]}" gateway status --deep
```

1. **Gateway 確定未執行，且已安裝對應服務：** 啟動該服務，再查狀態。若 owner／profile 被拒絕，先核對 CLI 提示的實際 owner，不加 `--force` 或 `--all`。

   ```bash
   "${hermes_cmd[@]}" gateway start
   "${hermes_cmd[@]}" gateway status --deep
   ```

2. **Gateway 確定未執行，且沒有安裝服務：** 在另一個終端重做上述 venv／profile 選擇後，前景啟動 gateway；保留該終端，再回原終端重試原啟動指令。不要在已有 owner 時另開一個 gateway，也不要加 `--replace`。

   ```bash
   "${hermes_cmd[@]}" gateway run
   ```

3. **Gateway 已就緒但 CLI 仍失敗：** 先重試原指令一次，保留同一 profile 與錯誤輸出。若有 `HERMES_TUI_GATEWAY_URL`，核對是否為原本要連的目標；只在確認設定錯誤後更正，不盲目清除它以切換成本機 gateway。`status` 顯示執行中仍不等於 WebSocket／原 CLI 路徑已通過；持續失敗就繼續蒐集遮敏後的診斷，不反覆重啟。

4. **已確認 owner 異常且安排好維護窗口時，才考慮受控重啟：** 先保留紀錄，確認受影響工作均已結束；multiplexer 可能服務多個 profiles。在維護終端執行下列命令並尊重活動工作／owner 的拒絕提示，**不加 `--force`／`--all`**。手動 gateway 可能轉為前景執行，請保留該終端，另開終端以同一 venv／profile 查狀態與重試原指令。

   ```bash
   "${hermes_cmd[@]}" gateway restart
   ```

以上是環境校正、服務啟動與受控復原的操作指引，**並未在這次診斷中執行啟動／重啟，也不是對本次錯誤已驗證的修復**。若仍失敗，請附原啟動指令、`gateway status --deep` 與已遮敏的近期 gateway log；不要刪鎖檔、改用 local fallback 或忽略服務拒絕訊息。

### Pi 2B: Gateway connection failure (English; cause not confirmed)

The following error was reported on Pi 2B with `0.22.5.post3`:

```text
Error: Gateway connection failed; no local fallback
```

**The original failure has not been reproduced and its root cause is unconfirmed. No fix has been verified.** The user confirmed the active venv was `~/.venvs/hermes-iot-0.22.5`. Later read-only checks found the existing gateway `ready`, its local API TCP port reachable, and one WebSocket handshake successful. That only verifies that particular connection, not the original CLI command, selected profile, cold start, or long-lived connection. The diagnostic made no model requests, created no conversation sessions, and did not restart services or change configuration.

The message means the CLI did not complete its gateway connection and did not fall back to local execution. **It does not, by itself, prove that the gateway is stopped or the venv is broken.** Preserve the error before trying recovery; do not force a local fallback, delete PID/lock files, reinstall packages, or repeatedly restart services to bypass it.

Collect these read-only details:

```bash
printf 'VIRTUAL_ENV=%s\n' "${VIRTUAL_ENV:-<not activated>}"
command -v hermes
python -c 'import sys; from importlib.metadata import version; print(sys.executable); print(version("hermes-agent-iot"))'
```

Also provide the **exact failing launch command and error output**, including any `-p` profile arguments. Keep the same profile and `HERMES_HOME`; do not mix old and new venvs. If `HERMES_TUI_GATEWAY_URL` was configured, report whether it is set and a credential-redacted target. Never post `.env`, API keys, tokens, or credential-bearing URLs. A later successful handshake does not establish why the original command failed.

#### Conditional recovery, not a confirmed root-cause fix

Preserve the original error and profile selection first. If the command resolves to an old environment, reactivate the intended venv and clear the shell's command cache instead of reinstalling:

```bash
source ~/.venvs/hermes-iot-0.22.5/bin/activate
hash -r
command -v hermes

hermes_cmd=(hermes)  # Default profile ONLY if the original command had no -p.
# Otherwise use: hermes_cmd=(hermes -p your-original-profile)
# Preserve the original HERMES_HOME; do not redirect it to another home.
"${hermes_cmd[@]}" gateway status --deep
```

1. **Gateway confirmed stopped, with a matching service already installed:** Start that service and check status again. If ownership/profile checks refuse the operation, inspect the reported owner rather than adding `--force` or `--all`.

   ```bash
   "${hermes_cmd[@]}" gateway start
   "${hermes_cmd[@]}" gateway status --deep
   ```

2. **Gateway confirmed stopped, with no installed service or existing owner:** In another terminal, repeat the same venv/profile selection above, then run the gateway in the foreground. Keep that terminal open and retry the original launch command from the first terminal. Do not start a second owner or add `--replace`.

   ```bash
   "${hermes_cmd[@]}" gateway run
   ```

3. **Gateway ready, but the CLI still fails:** Retry the original command once, retaining the same profile and error output. If `HERMES_TUI_GATEWAY_URL` is set, verify that it names the intended target; correct it only after confirming a configuration mistake. Do not blindly unset it to switch to a local gateway. A running process/status is not proof that the WebSocket or original CLI path works. If the error persists, collect redacted diagnostics instead of restarting repeatedly.

4. **Owner confirmed unhealthy, with an agreed maintenance window:** Preserve logs and finish all affected work before a controlled restart. A multiplexer may serve several profiles. Run the following in a maintenance terminal, respect active-work/ownership refusals, and **do not add `--force` or `--all`**. A manually managed gateway may remain in the foreground; keep its terminal open and use another terminal with the same venv/profile to check status and retry the original command.

   ```bash
   "${hermes_cmd[@]}" gateway restart
   ```

These are environment correction, startup, and controlled-recovery instructions. **No startup/restart actions were performed during this diagnostic, and none is a verified repair for this incident.** If it persists, provide the exact launch command, `gateway status --deep` output, and recent credential-redacted gateway logs. Do not delete locks, enable a local fallback, or bypass service refusals.

### Source checkout

Use the maintained `pi2-lite` branch when you need the complete repository assets:

```bash
git clone --branch pi2-lite --depth 1 \
  https://github.com/matttest0080-prog/hermes-agent-iot.git
cd hermes-agent-iot
bash setup-pi2-minimal.sh --profile minimal
source ~/.hermes-venv/bin/activate
hermes setup model
hermes
```

> Keep the clone directory. The source installer uses an editable Python installation, so moving or deleting the checkout can break the environment.

### Pi 2B 源碼實機驗收（未發布候選）

2026-11-13 在實體 Raspberry Pi 2 Model B Rev 1.1（`armv7l`、921 MiB、Raspbian 13 Trixie、Python 3.13.5）以來源 commit `690dc97c4bf4342d626a1cf3c7025f634aa7d262` 驗收 `0.23.0.post1` 的 `minimal` profile。全新隔離 venv 安裝完成，`pip check`、核心 CLI imports 與 `hermes --help` 通過。測試使用獨立 `HERMES_HOME`；**此版本未發布到 PyPI，亦未建立 release tag**。本次沒有呼叫模型或 gateway，因此不代表模型回合或其他 profiles 已驗收。詳見 [Pi 2 驗收紀錄](README_PI2.md#unreleased-source-candidate-hardware-test-0230post1)。

### Pi 2B source hardware validation (unreleased candidate)

On 2026-11-13, source commit `690dc97c4bf4342d626a1cf3c7025f634aa7d262` (`0.23.0.post1`) passed a fresh isolated `minimal` install on a physical Raspberry Pi 2 Model B Rev 1.1 (`armv7l`, 921 MiB, Raspbian 13 Trixie, Python 3.13.5). The installer, `pip check`, core CLI imports, and `hermes --help` passed with a separate `HERMES_HOME`. This candidate is **not published to PyPI and has no release tag**. No model request or gateway run was made; this does not validate a model round-trip or other profiles. See the [detailed Pi 2 test record](README_PI2.md#unreleased-source-candidate-hardware-test-0230post1).

### Pi 2B pre-release wheel-candidate test for `0.23.1`

On 2026-11-16, before publication, the sanitized local candidate wheel built from commit `22678bc6d5175d0e8a59853ef2f4e940c3abb8ba` (`hermes_agent_iot-0.23.1-py3-none-any.whl`, SHA-256 `a54c171f419ee41c5215d0a2be9dcbcdf9a9cc6e50891cfe5f6ab7f153dac33a`) was installed on a physical Pi 2 Model B Rev 1.1 (`armv7l`, 921 MiB, Raspbian 13 Trixie, Python 3.13.5). Hash-locked `minimal` dependencies, wheel metadata/version, `pip check`, isolated `minimal` profile setup, core imports, and `hermes --help` passed. The candidate was not the final PyPI wheel (published SHA-256 `ad2516e3b3eddc39e04bc7324a317be6f4f8520c8313140850520079b8729df9`); the final artifact passed tag CI clean-wheel smoke but was not installed on Pi 2. No model request or gateway run was made. See the [detailed Pi 2 test record](README_PI2.md#pre-release-wheel-candidate-hardware-test-0231-2026-11-16) and [release record](docs/release-v0.23.1.md).

## Install Profiles

| Profile | Intended target |
| --- | --- |
| `minimal` | Raspberry Pi 2 / ARMv7 / 1 GB baseline |
| `iot` | MQTT, Home Assistant, MCP/ACP and related IoT integrations |
| `rag` | IoT plus Honcho / remote-first RAG |
| `full` | Stronger Raspberry Pi, ARM64, x86 edge server or VM |
| `dev` | Contributor and development systems |

Keep the PyPI extra and setup profile aligned. For example:

```bash
python -m pip install 'hermes-agent-iot[iot]==1.1.0'
hermes-iot setup --profile iot
```

`full` and `dev` are not recommended for Raspberry Pi 2 / 1 GB systems.

## Project Status

| Capability | Status |
| --- | --- |
| Raspberry Pi 2 / ARMv7 minimal install | ✅ Verified |
| Public PyPI package | ✅ Available |
| Minimal dependency profile | ✅ Available |
| IoT dependency profile | ✅ Available |
| MQTT integration | ✅ Available |
| Home Assistant integration | ✅ Available |
| Remote-first RAG | ✅ Available |
| Robotics documentation | ✅ Available |
| GPIO abstraction | 🛠 Roadmap |
| I2C device layer | 🛠 Roadmap |
| PWM / servo control | 🛠 Roadmap |
| Sensor plugin framework | 🛠 Roadmap |
| ESP32 MQTT bridge | 🛠 Roadmap |

## Documentation

- [IoT Project Overview](IOT_PROJECT.md) — project goals, support status, profiles, and roadmap.
- [Raspberry Pi 2 Quick Start](README_PI2.md) — dependency matrix, configuration profiles, and Pi2 safety guidance.
- [Raspberry Pi 2 Manual](RASPBERRY_PI2_MANUAL.md) — detailed Pi2 deployment documentation.
- [Robotics](ROBOTICS.md) — robotics integration notes.
- [Security Policy](SECURITY.md) — vulnerability reporting and security guidance.
- [Upstream Hermes Agent documentation](https://hermes-agent.nousresearch.com/docs/) — general Hermes Agent features, providers, gateways, desktop/server usage, and integrations.

## Upstream vs Hermes Agent IoT

| Area | Upstream Hermes Agent | Hermes Agent IoT |
| --- | --- | --- |
| General desktop/server agent | Primary target | Uses upstream foundation |
| Raspberry Pi 2 / ARMv7 | Not primary target | Primary compatibility target |
| 1 GB-class minimal profile | General dependency model | Dedicated `minimal` profile |
| MQTT / Home Assistant deployment | General integrations | Dedicated `iot` profile |
| Low-resource edge deployment | General runtime | Primary fork focus |
| Robotics | General agent scope | IoT/robotics-oriented documentation and roadmap |

This fork may intentionally lag upstream `main` while dependency changes, IoT patches, and ARMv7 compatibility are reviewed and validated. For general desktop/server Hermes Agent usage, prefer the upstream project.

## 發行與驗證紀錄

### 目前 PyPI 發行版：`1.1.0`（full upstream `v1.1.0` 同步＋fork Pi 2 修補）

- Package／tag：`hermes-agent-iot 1.1.0`／[`iot-v1.1.0`](https://github.com/matttest0080-prog/hermes-agent-iot/releases/tag/iot-v1.1.0)，tag 指向 merge commit `705505dfb4`（PR #111 code sync + PR #112 catalog sync）。
- [PyPI wheel 與正式 SHA-256](https://pypi.org/project/hermes-agent-iot/1.1.0/#files)：`hermes_agent_iot-1.1.0-py3-none-any.whl`（20,665,519 bytes），`dc9e177dd88a39e2ba8f3e50297067ea0e808a17f9cc6d502bee094c535479dc`，上傳 `2026-12-28T04:31:39.734211Z`；[發布與驗收紀錄](docs/release-v1.1.0.md)。
- 內容：完整同步 upstream `v1.1.0`（Python Plugin SDK beta `hermes_sdk`、computer-use 多步規劃、voice chat providers、新模型、tool allow/ask/deny、terminal secret isolation、dashboard one-use link、`hermes proxy` token、revoked skills 等），並保留 Pi 2 Python 3.11–3.13 支援、MQTT、local-llama preset、`minimum_tool_context_length` floor 與 armv7l PATH fallback；改用官方 `browser-harness==0.1.16`（Pillow 13）。catalog 同步保留 3 個不相容／無效 entry 的舊版（見 release record）。
- **`1.1.0` 已用正式 PyPI wheel 做 Pi 2B 實機驗收**：wheel SHA-256 與 PyPI 一致，`pip check` 乾淨、`browser-harness 0.1.16`、`aiohttp` 未安裝；one-shot `PI2-1.1.0-PUBLISHED-OK` 首輪 150 s／第二輪 37 s；terminal tool `uname -m` **2.1 s**，回覆 `V110P-TOOLS armv7l`（41 s）。先前版本紀錄見 [1.0.7.post1](docs/release-v1.0.7.post1.md)／[1.0.7](docs/release-v1.0.7.md)／[1.0.6](docs/release-v1.0.6.md)／[1.0.1](docs/release-v1.0.1.md)／[1.0.0](docs/release-v1.0.0.md)。
- **Pi 2 profile 不含 desktop**：upstream v1.1.0 的桌面／JS 工具鏈不在 Pi 2 Python 安裝路徑內；upstream 的 `engines.node >=26` 也沒有 `linux-armv7l` 建置（v22 才有）。Python 路徑不受影響，`requires-python` 與 upstream 同為 `>=3.11,<3.15`。
- 升級建議使用**全新 venv**，保留舊環境與服務供回復。舊 1.0.x 環境可能仍有 `browser-harness-hermes-compat`，不要與官方 `browser-harness` 混裝。

### 歷史已發布驗證：`0.22.5.post3`

以下驗收只對應 `0.22.5.post3`，不是目前版本 `1.1.0`：

- [PyPI 版本與正式檔案雜湊](https://pypi.org/project/hermes-agent-iot/0.22.5.post3/#files)／[GitHub release](https://github.com/matttest0080-prog/hermes-agent-iot/releases/tag/iot-v0.22.5.post3)。Wheel SHA-256：`46ae064a902296cb744a16ead141cf4707456b38b8a93d98f510da07b738422a`；[舊版發布與驗收範圍](docs/release-v0.22.5.post3.md)。
- Pi 2B Rev 1.1（ARMv7、921 MiB RAM、Python 3.13.5）實測：該版正式 wheel 完成五 profiles hash dry-run、minimal 安裝與 `pip check`、10 項 smoke、12 項 SQLite deadline／逐 byte 回滾控制，整體 exit 0，installed bytes 匹配該版 PyPI wheel。**實際只安裝 minimal**；localhost fixture 不是實際模型、MQTT／HA／GPIO／CDP 或長期負載驗收，未修改既有服務。

### 歷史已發布驗證：0.22.2.post1

以下保留舊版 receipt，**不是 0.22.5.post3 的 artifact 或安全驗證**：

- PyPI: [`hermes-agent-iot 0.22.2.post1`](https://pypi.org/project/hermes-agent-iot/0.22.2.post1/)
- Tag: `iot-v0.22.2.post1`
- Commit: `2c08f4ec97445d8f26ab5c35515b2f94652aaddf`
- Wheel: `hermes_agent_iot-0.22.2.post1-py3-none-any.whl`
- Wheel SHA-256: `e46b7049940f14928d0dd014f44494126faca261363e9240fa700fb84d13fd8f`
- Workflow: https://github.com/matttest0080-prog/hermes-agent-iot/actions/runs/39356318990
- Python: `>=3.11,<3.15`
- Physical validation: Raspberry Pi 2 Model B Rev 1.1, 32-bit ARMv7, 921 MiB RAM, Python 3.13.5

The `minimal` wheel baseline was clean-installed from public PyPI on physical Raspberry Pi 2 hardware on 2026-10-20: `pip check` clean, `hermes --version` = 0.22.2.post1, wheel SHA-256 matched, and a one-shot agent turn returned `PI2-OK` in 81.6 s using a remote model over SSH. That verifies the Pi 2 client/runtime path, not local inference on the Pi. Heavier optional extras require hardware appropriate to their dependency set.

## Updating a Pi2 Installation

Update method depends on how Hermes Agent IoT was installed.

### `hermes-iot` has no `update` command

`hermes-iot` only supports `setup` and `profile show`:

```text
hermes-iot setup --profile <minimal|iot|rag|full|dev>
hermes-iot profile show
```

`hermes-iot update` fails with `invalid choice: 'update'`. Use `hermes update`
for a source checkout, or `pip install --upgrade` for a PyPI wheel install.

### Source checkout (git clone)

Always keep updates pinned to the `pi2-lite` branch. Preview and update with
the Hermes updater, then rerun the original profile installer:

```bash
cd ~/hermes-agent-iot
source ~/.hermes-venv/bin/activate

# Preview only
hermes update --check --branch pi2-lite

# Apply update, then restore the Pi2 profile dependency set
hermes update --branch pi2-lite --backup
bash setup-pi2-minimal.sh --profile minimal
```

Or update the checkout manually:

```bash
cd ~/hermes-agent-iot
source ~/.hermes-venv/bin/activate

git status --short
git switch pi2-lite
git fetch origin pi2-lite
git merge --ff-only origin/pi2-lite

bash setup-pi2-minimal.sh --profile minimal
```

Replace `minimal` with the profile originally installed (`iot`, `rag`, `full`,
or `dev`). In IoT release 0.20.4 and later, a bare `hermes update` detects the
`hermes-agent-iot` distribution and defaults to `pi2-lite`; an explicit
`--branch pi2-lite` remains useful in automation for auditability. Rerun the
profile installer after a source update.

### PyPI wheel install (`pip install hermes-agent-iot[...]`)

A PyPI wheel install has no `.git` checkout, so `hermes update` is not usable
(`✗ Not a git repository — cannot check for updates.`). Upgrade with pip
instead, inside the same virtual environment:

```bash
source ~/.hermes-venv/bin/activate
python -m pip install --upgrade 'hermes-agent-iot[minimal]'
python -m pip check
hermes --version
```

Replace `minimal` with the installed profile (`iot`, `rag`, or `full`). A fresh
venv is still recommended when switching versions to avoid mixing old and new
`browser-harness` / Pillow packages.

## Roadmap

- [x] Raspberry Pi 2 / ARMv7 installation path
- [x] Low-resource dependency profile
- [x] IoT dependency profile
- [x] MQTT / Home Assistant integration path
- [x] Public PyPI package
- [x] Physical Raspberry Pi 2 validation
- [ ] GPIO abstraction
- [ ] I2C device abstraction
- [ ] PWM / servo control
- [ ] Sensor plugin framework
- [ ] Robotics skill framework
- [ ] ESP32 MQTT bridge
- [ ] Raspberry Pi 3 / 4 / 5 validation matrix

## Upstream Desktop / Server Installation

Hermes Agent IoT is primarily for Raspberry Pi and edge deployments. For general desktop or server use, install the upstream Hermes Agent.

### Windows (native PowerShell)

```powershell
iex (irm https://hermesagent.com/install.ps1)
```

The source installer delegates Python 3.14, Node.js, npm, pnpm, ripgrep, FFmpeg,
and Python dependencies to PM. If Git is absent, it stages the verified Git
for Windows archive in Hermes' tool store. It does not replace your system Git.
See [installation methods](https://hermesagent.com/docs/getting-started/installation)
for the separate MSIX/App Installer package and its update ownership.

### Linux / macOS / WSL2

```bash
curl -fsSL https://hermesagent.com/install.sh | bash
```

> **Android / Termux:** A signed APT repository is available for aarch64 devices, with a `stable` channel (tagged releases) and a prerelease `canary` channel. The package includes Python, Node.js, and the TUI. Use the [Termux guide](https://hermesagent.com/docs/getting-started/termux), not the desktop/server installer script.
>
> **Windows:** Native Windows is fully supported — the PowerShell one-liner above installs everything. If you'd rather use WSL2, the Linux command works there too. Native Windows install lives under `%LOCALAPPDATA%\hermes`; WSL2 installs under `~/.hermes` as on Linux.

These upstream installers do not install this fork's Pi2-specific profiles or IoT packaging.

## About Hermes Agent

Hermes Agent is the self-improving AI agent developed by [Nous Research](https://nousresearch.com). It provides a terminal interface, persistent learning and memory, scheduled automations, subagents, multiple execution backends, messaging gateways, and support for multiple LLM providers.

Hermes Agent IoT does not replace the upstream project. It adapts that foundation for Raspberry Pi 2, ARMv7, low-resource edge nodes, MQTT/Home Assistant environments, and future robotics integrations.

## License and Attribution

Hermes Agent IoT is derived from [NousResearch/hermes-agent](https://github.com/NousResearch/hermes-agent) and follows this repository's [MIT License](LICENSE). Preserve upstream copyright and attribution when redistributing derived work.

**Forks & third-party credentials:** Open-source forks and redistributions of Hermes Agent need their own Google Cloud OAuth client and must not reuse Nous Research's Client ID. A fork's own client will not get Connect with Gemini access unless Google approves it.

Upstream Hermes Agent is built by [Nous Research](https://nousresearch.com); Hermes Agent IoT is an independent fork maintained by [matttest0080-prog](https://github.com/matttest0080-prog).

**To verify your copy is authentic:**

```powershell
# Install GitHub CLI if needed
winget install --id GitHub.cli

# Login to GitHub
gh auth login

# Run verification
$uv = "$env:LOCALAPPDATA\hermes\bin\uv.exe"
$ver = (& $uv --version).Split(' ')[1]
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$zip = "$env:TEMP\uv.zip"
Invoke-WebRequest "https://github.com/astral-sh/uv/releases/download/$ver/uv-x86_64-pc-windows-msvc.zip" -OutFile $zip -UseBasicParsing
gh attestation verify $zip --repo astral-sh/uv
Expand-Archive $zip "$env:TEMP\uv_x" -Force
(Get-FileHash "$env:TEMP\uv_x\uv.exe").Hash -eq (Get-FileHash $uv).Hash
```

If attestation says "Verification succeeded" and the last line prints `True`, you're good.

**To whitelist Hermes:**
- **Windows Defender:** Run PowerShell as Admin → `Add-MpPreference -ExclusionPath "$env:LOCALAPPDATA\hermes\bin"`
- **Bitdefender:** Add an exception in the Bitdefender console (Protection > Antivirus > Settings > Manage Exceptions)
- Whitelist the **folder**, not the file hash — Hermes updates `uv` and the hash changes every version

For more context, see the upstream Astral reports: [astral-sh/uv#13553](https://github.com/astral-sh/uv/issues/13553), [astral-sh/uv#15011](https://github.com/astral-sh/uv/issues/15011), [astral-sh/uv#10079](https://github.com/astral-sh/uv/issues/10079).

---

## Getting Started

```bash
hermes              # Interactive CLI — start a conversation
hermes model        # Choose your LLM provider and model
hermes tools        # Configure which tools are enabled
hermes config set   # Set individual config values
hermes config get   # Print individual config values
hermes gateway      # Start the messaging gateway (Telegram, Discord, etc.)
hermes setup        # Run the full setup wizard (configures everything at once)
hermes update       # Update to the latest version
hermes doctor       # Diagnose any issues
```

📖 **[Full documentation →](https://hermesagent.com/docs/)**

---

## Skip the API-key collection — Nous Portal

Hermes works with whatever provider you want — that's not changing. But if you'd rather not collect five separate API keys for the model, web search, image generation, TTS, and a cloud browser, **[Nous Portal](https://portal.nousresearch.com)** covers all of them under one subscription:

- **300+ models** — pick any of them with `/model <name>`
- **Tool Gateway** — web search, image generation (FAL), text-to-speech (OpenAI), cloud browser (Browser Use), all routed through your sub. No extra accounts.

One command from a fresh install:

```bash
hermes setup --portal
```

That logs you in via OAuth, sets Nous as your provider, and turns on the Tool Gateway. Check what's wired up any time with `hermes portal info`. Full details on the [Tool Gateway docs page](https://hermesagent.com/docs/user-guide/features/tool-gateway).

You can still bring your own keys per-tool whenever you want — the gateway is per-backend, not all-or-nothing.

---

## CLI vs Messaging Quick Reference

Hermes has two entry points: start the terminal UI with `hermes`, or run the gateway and talk to it from Telegram, Discord, Slack, WhatsApp, Signal, or Email. Once you're in a conversation, many slash commands are shared across both interfaces.

| Action                         | CLI                                           | Messaging platforms                                                              |
| ------------------------------ | --------------------------------------------- | -------------------------------------------------------------------------------- |
| Start chatting                 | `hermes`                                      | Run `hermes gateway setup` + `hermes gateway start`, then send the bot a message |
| Start fresh conversation       | `/new` or `/reset`                            | `/new` or `/reset`                                                               |
| Change model                   | `/model [provider:model]`                     | `/model [provider:model]`                                                        |
| Set a personality              | `/personality [name]`                         | `/personality [name]`                                                            |
| Retry or undo the last turn    | `/retry`, `/undo`                             | `/retry`, `/undo`                                                                |
| Compress context / check usage | `/compress`, `/usage`, `/insights [--days N]` | `/compress`, `/usage`, `/insights [days]`                                        |
| Browse skills                  | `/skills` or `/<skill-name>`                  | `/<skill-name>`                                                                  |
| Interrupt current work         | `Ctrl+C` or send a new message                | `/stop` or send a new message                                                    |
| Platform-specific status       | `/platforms`                                  | `/status`, `/sethome`                                                            |

For the full command lists, see the [CLI guide](https://hermesagent.com/docs/user-guide/cli) and the [Messaging Gateway guide](https://hermesagent.com/docs/user-guide/messaging).

---

## Documentation

All documentation lives at **[hermesagent.com/docs](https://hermesagent.com/docs/)**:

| Section                                                                                             | What's Covered                                             |
| --------------------------------------------------------------------------------------------------- | ---------------------------------------------------------- |
| [Quickstart](https://hermesagent.com/docs/getting-started/quickstart)                 | Install → setup → first conversation in 2 minutes          |
| [CLI Usage](https://hermesagent.com/docs/user-guide/cli)                              | Commands, keybindings, personalities, sessions             |
| [Configuration](https://hermesagent.com/docs/user-guide/configuration)                | Config file, providers, models, all options                |
| [Messaging Gateway](https://hermesagent.com/docs/user-guide/messaging)                | Telegram, Discord, Slack, WhatsApp, Signal, Home Assistant |
| [Security](https://hermesagent.com/docs/user-guide/security)                          | Command approval, DM pairing, container isolation          |
| [Tools & Toolsets](https://hermesagent.com/docs/user-guide/features/tools)            | 40+ tools, toolset system, terminal backends               |
| [Skills System](https://hermesagent.com/docs/user-guide/features/skills)              | Procedural memory, Skills Hub, creating skills             |
| [Memory](https://hermesagent.com/docs/user-guide/features/memory)                     | Persistent memory, user profiles, best practices           |
| [MCP Integration](https://hermesagent.com/docs/user-guide/features/mcp)               | Connect any MCP server for extended capabilities           |
| [Cron Scheduling](https://hermesagent.com/docs/user-guide/features/cron)              | Scheduled tasks with platform delivery                     |
| [Context Files](https://hermesagent.com/docs/user-guide/features/context-files)       | Project context that shapes every conversation             |
| [Architecture](https://hermesagent.com/docs/developer-guide/architecture)             | Project structure, agent loop, key classes                 |
| [Contributing](https://hermesagent.com/docs/developer-guide/contributing)             | Development setup, PR process, code style                  |
| [CLI Reference](https://hermesagent.com/docs/reference/cli-commands)                  | All commands and flags                                     |
| [Environment Variables](https://hermesagent.com/docs/reference/environment-variables) | Complete env var reference                                 |

---

## Migrating from OpenClaw or another agent

If you're coming from OpenClaw, Claude Code, Codex CLI or Cursor, Hermes can import your settings, memories and skills (and, for OpenClaw, API keys when you ask for them).

**During setup:** `hermes setup` asks whether to import from another agent, pre-selects the ones it finds (`~/.openclaw`, `~/.claude`, `~/.codex`, `~/.cursor`), installs the official `agent-importers` plugin and runs the import with a preview first.

**Anytime after install:**

```bash
hermes plugins install agent-importers          # once per profile
hermes import-agent openclaw                    # interactive migration (full preset)
hermes import-agent openclaw --dry-run          # preview what would be migrated
hermes import-agent openclaw --migrate-secrets  # also bring allowlisted API keys
hermes import-agent claude-code                 # or codex / cursor
```

What gets imported from OpenClaw:

- **SOUL.md** — persona file
- **Memories** — MEMORY.md and USER.md entries
- **Skills** — user-created skills → `~/.hermes/skills/openclaw-imports/`
- **Command allowlist** — approval patterns
- **Messaging settings** — platform configs, allowed users, working directory
- **API keys** — allowlisted secrets (Telegram, OpenRouter, OpenAI, Anthropic, ElevenLabs), only with `--migrate-secrets`
- **TTS assets** — workspace audio files
- **Workspace instructions** — AGENTS.md (with `--workspace-target`)

`hermes claw migrate` still works as the older spelling. See the [OpenClaw migration guide](https://hermesagent.com/docs/guides/migrate-from-openclaw) and [Import from Other Agents](https://hermesagent.com/docs/user-guide/import-from-other-agents).

---

## Contributing

We welcome contributions! See the [Contributing Guide](https://hermesagent.com/docs/developer-guide/contributing) for development setup, code style, and PR process.

Start with the [PM developer workflow](apps/docs/content/en/reference/package-management.md#developer-workflow)
for activation, daily use, dependency changes, and leaving the environment.
[Development Setup](CONTRIBUTING.md#development-setup) covers the separate test environment and verification commands.

---

## Community

- 💬 [Discord](https://discord.gg/NousResearch)
- 📚 [Skills Hub](https://agentskills.io)
- 🐛 [Issues](https://github.com/NousResearch/hermes-agent/issues)
- 🔌 [computer-use-linux](https://github.com/avifenesh/computer-use-linux) — Linux desktop-control MCP server for Hermes and other MCP hosts, with AT-SPI accessibility trees, Wayland/X11 input, screenshots, and compositor window targeting.
- 🔌 [HermesClaw](https://github.com/AaronWong1999/hermesclaw) — Community WeChat bridge: Run Hermes Agent and OpenClaw on the same WeChat account.
- 📱 [hermes-agent-iot-termux-armv7](https://github.com/aezurita/hermes-agent-iot-termux-armv7) — Community guide, installer, and prebuilt ARMv7 (`android_24_armeabi_v7a`, Android 7.0+ / API 24) wheels for running `hermes-agent-iot 0.21.0.post1` natively on 32-bit Android (verified on Android 8.1 Oreo, Termux, Python 3.13), including `os.link → os.replace`, `psutil` Android platform patch, and `patchelf` `libpython3.so` fix.

---

## License

MIT — see [LICENSE](LICENSE).

**Forks & third-party credentials:** Open-source forks and redistributions of Hermes Agent need their own Google Cloud OAuth client and must not reuse Nous Research's Client ID. A fork's own client will not get Connect with Gemini access unless Google approves it.

Upstream Hermes Agent is built by [Nous Research](https://nousresearch.com); Hermes Agent IoT is an independent fork maintained by [matttest0080-prog](https://github.com/matttest0080-prog).
