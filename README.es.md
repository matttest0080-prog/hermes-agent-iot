<p align="center">
  <img src="assets/banner.png" alt="Hermes Agent IoT" width="100%">
</p>

# Hermes Agent IoT

> Agente Hermes ligero para Raspberry Pi 2 / ARMv7, MQTT, Home Assistant, robótica e IA de borde de bajos recursos.

<p align="center">
  <a href="https://pypi.org/project/hermes-agent-iot/"><img src="https://img.shields.io/badge/PyPI-hermes--agent--iot-blue?style=for-the-badge" alt="PyPI"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="License: MIT"></a>
  <a href="https://github.com/NousResearch/hermes-agent"><img src="https://img.shields.io/badge/Upstream-NousResearch%2Fhermes--agent-blueviolet?style=for-the-badge" alt="Upstream Hermes Agent"></a>
  <a href="README_PI2.md"><img src="https://img.shields.io/badge/Raspberry%20Pi%202-ARMv7-C51A4A?style=for-the-badge&logo=raspberrypi&logoColor=white" alt="Raspberry Pi 2"></a>
</p>

<p align="center">
  <a href="README.md"><img src="https://img.shields.io/badge/Lang-English-lightgrey?style=for-the-badge" alt="English"></a>
  <a href="README.es.md"><img src="https://img.shields.io/badge/Lang-Español-orange?style=for-the-badge" alt="Español"></a>
  <a href="README.zh-CN.md"><img src="https://img.shields.io/badge/Lang-中文-red?style=for-the-badge" alt="中文"></a>
</p>

Hermes Agent IoT es un fork de [NousResearch/hermes-agent](https://github.com/NousResearch/hermes-agent) centrado en IoT y robótica. La rama mantenida `pi2-lite` se enfoca en despliegues restringidos de Raspberry Pi y edge, preservando el runtime y el ecosistema del Hermes Agent upstream.

## ¿Por qué Hermes Agent IoT?

- **Raspberry Pi 2 / ARMv7:** ruta de instalación de bajos recursos verificada para hardware de clase 1 GB.
- **Perfiles IoT:** perfiles de dependencias para MQTT, Home Assistant, MCP/ACP y RAG remoto (remote-first).
- **Despliegue edge-first:** mantén la inferencia pesada de IA en remoto mientras la Raspberry Pi maneja la orquestación del agente y la integración de dispositivos.
- **Dirección de robótica:** base para GPIO, I2C, PWM, sensores, actuadores y habilidades de robótica.
- **Consciente del upstream:** los cambios de compatibilidad IoT y ARMv7 se revisan por separado del rápido desarrollo upstream.

## Inicio rápido — Raspberry Pi 2

Hermes Agent IoT requiere Python `>=3.11,<3.15`. Instálalo en un entorno virtual:

```bash
python3 --version
python3 -m venv ~/.venvs/hermes-iot
source ~/.venvs/hermes-iot/bin/activate
python -m pip install --upgrade pip
python -m pip install 'hermes-agent-iot[minimal]==1.1.0'
python -m pip check

hermes-iot setup --profile minimal
hermes-iot profile show
hermes setup model
hermes
```

> No uses pip del sistema, `sudo pip` ni `--break-system-packages`.

### Checkout del código fuente

Usa la rama mantenida `pi2-lite` cuando necesites los recursos completos del repositorio:

```bash
git clone --branch pi2-lite --depth 1 \
  https://github.com/matttest0080-prog/hermes-agent-iot.git
cd hermes-agent-iot
bash setup-pi2-minimal.sh --profile minimal
source ~/.hermes-venv/bin/activate
hermes setup model
hermes
```

> Conserva el directorio del clon. El instalador de código fuente usa una instalación editable de Python, por lo que mover o eliminar el checkout puede romper el entorno.

## Perfiles de instalación

| Perfil | Destino previsto |
| --- | --- |
| `minimal` | Línea base Raspberry Pi 2 / ARMv7 / 1 GB |
| `iot` | MQTT, Home Assistant, MCP/ACP e integraciones IoT relacionadas |
| `rag` | IoT más Honcho / RAG remoto (remote-first) |
| `full` | Raspberry Pi más potente, ARM64, servidor edge x86 o VM |
| `dev` | Sistemas de contribución y desarrollo |

Mantén alineados el extra de PyPI y el perfil de setup. Por ejemplo:

```bash
python -m pip install 'hermes-agent-iot[iot]==1.1.0'
hermes-iot setup --profile iot
```

`full` y `dev` no se recomiendan para sistemas Raspberry Pi 2 / 1 GB.

## Estado del proyecto

| Capacidad | Estado |
| --- | --- |
| Instalación mínima Raspberry Pi 2 / ARMv7 | ✅ Verificado |
| Paquete PyPI público | ✅ Disponible |
| Perfil de dependencias mínimo | ✅ Disponible |
| Perfil de dependencias IoT | ✅ Disponible |
| Integración MQTT | ✅ Disponible |
| Integración Home Assistant | ✅ Disponible |
| RAG remoto (remote-first) | ✅ Disponible |
| Documentación de robótica | ✅ Disponible |
| Abstracción GPIO | 🛠 Hoja de ruta |
| Capa de dispositivos I2C | 🛠 Hoja de ruta |
| Control PWM / servos | 🛠 Hoja de ruta |
| Framework de plugins de sensores | 🛠 Hoja de ruta |
| Puente MQTT ESP32 | 🛠 Hoja de ruta |

## Documentación

- [Resumen del proyecto IoT](IOT_PROJECT.md) — objetivos, estado de soporte, perfiles y hoja de ruta.
- [Inicio rápido de Raspberry Pi 2](README_PI2.md) — matriz de dependencias, perfiles de configuración y guía de seguridad para Pi2.
- [Manual de Raspberry Pi 2](RASPBERRY_PI2_MANUAL.md) — documentación detallada de despliegue en Pi2.
- [Robótica](ROBOTICS.md) — notas de integración de robótica.
- [Política de seguridad](SECURITY.md) — reporte de vulnerabilidades y guía de seguridad.
- [Documentación del Hermes Agent upstream](https://hermes-agent.nousresearch.com/docs/) — características generales, proveedores, gateways, uso de escritorio/servidor e integraciones.

## Upstream vs Hermes Agent IoT

| Área | Hermes Agent upstream | Hermes Agent IoT |
| --- | --- | --- |
| Agente general de escritorio/servidor | Objetivo principal | Usa la base upstream |
| Raspberry Pi 2 / ARMv7 | No es objetivo principal | Objetivo principal de compatibilidad |
| Perfil mínimo de clase 1 GB | Modelo de dependencias general | Perfil `minimal` dedicado |
| Despliegue MQTT / Home Assistant | Integraciones generales | Perfil `iot` dedicado |
| Despliegue edge de bajos recursos | Runtime general | Foco principal del fork |
| Robótica | Alcance general del agente | Documentación y hoja de ruta orientadas a IoT/robótica |

Este fork puede quedarse intencionalmente atrás del `main` upstream mientras se revisan y validan los cambios de dependencias, los parches IoT y la compatibilidad ARMv7. Para un uso general de escritorio/servidor, prefiere el proyecto upstream.

## Versión publicada y validación histórica en Pi 2

La versión actual publicada en PyPI es [`1.1.0`](https://pypi.org/project/hermes-agent-iot/1.1.0/) (= sincronización completa con upstream `v1.1.0` más los parches del fork para Pi 2; usa `browser-harness==0.1.16` oficial y Pillow 13), con [GitHub Release](https://github.com/matttest0080-prog/hermes-agent-iot/releases/tag/iot-v1.1.0); consulta el [registro de la 1.1.0](docs/release-v1.1.0.md). `1.1.0` está validada en hardware Raspberry Pi 2B (`pip check` limpio, `browser-harness 0.1.16`, sin `aiohttp`, `uname -m` por terminal en 2,5 s). El siguiente registro corresponde a la validación histórica de `0.22.2.post1`, no a la versión actual de PyPI:

- PyPI: [`hermes-agent-iot 0.22.2.post1`](https://pypi.org/project/hermes-agent-iot/0.22.2.post1/)
- Tag: `iot-v0.22.2.post1`
- Commit: `2c08f4ec97445d8f26ab5c35515b2f94652aaddf`
- Wheel: `hermes_agent_iot-0.22.2.post1-py3-none-any.whl`
- Wheel SHA-256: `e46b7049940f14928d0dd014f44494126faca261363e9240fa700fb84d13fd8f`
- Workflow: https://github.com/matttest0080-prog/hermes-agent-iot/actions/runs/39356318990
- Python: `>=3.11,<3.15`
- Validación física: Raspberry Pi 2 Model B Rev 1.1, ARMv7 de 32 bits, 921 MiB RAM, Python 3.13.5

El wheel `minimal` se instaló en limpio desde PyPI público en una Raspberry Pi 2 física el 2026-10-20: `pip check` limpio, `hermes --version` = 0.22.2.post1, SHA-256 coincidente y un turno one-shot real devolvió `PI2-OK` en 81,6 s con un modelo remoto por SSH. Esto valida la ruta cliente/runtime de Pi 2, no la inferencia local. Los extras opcionales más pesados requieren hardware acorde a sus dependencias.

### Prueba física del candidato fuente no publicado (2026-11-13)

En una Raspberry Pi 2 Model B Rev 1.1 física (`armv7l`, 921 MiB, Raspbian 13 Trixie, Python 3.13.5) se probó la instalación fuente `minimal` de `0.23.0.post1`, commit `690dc97c4bf4342d626a1cf3c7025f634aa7d262`. La instalación en un venv aislado terminó correctamente; `pip check`, las importaciones principales del CLI y `hermes --help` pasaron. Se utilizó un `HERMES_HOME` independiente, sin leer la configuración existente. Este candidato aún no se publicó en PyPI ni tiene tag de release. No se envió ninguna solicitud a un modelo ni se ejecutó el gateway; la prueba no valida una conversación real ni otros perfiles. Consulta el [registro detallado de hardware Pi 2](README_PI2.md#unreleased-source-candidate-hardware-test-0230post1).

### Validación física en Pi 2 del wheel candidato previo al lanzamiento `0.23.1`

El 2026-11-16 se instaló en una Raspberry Pi 2 Model B Rev 1.1 física (`armv7l`, 921 MiB, Raspbian 13 Trixie, Python 3.13.5) el wheel candidato local saneado, construido desde el commit `22678bc6d5175d0e8a59853ef2f4e940c3abb8ba` (SHA-256: `a54c171f419ee41c5215d0a2be9dcbcdf9a9cc6e50891cfe5f6ab7f153dac33a`). Las dependencias `minimal` se instalaron con hashes desde `requirements/pi2/minimal.lock`, y el candidato con `--no-deps`; pasaron la versión, `pip check`, la configuración del perfil `minimal` aislado, las importaciones principales del CLI y `hermes --help`. Se usaron un venv y `HERMES_HOME` independientes. No es el wheel final de PyPI (SHA-256 `ad2516e3b3eddc39e04bc7324a317be6f4f8520c8313140850520079b8729df9`), que sí pasó el clean-wheel smoke de tag CI, pero no se instaló en Pi 2. No hubo llamadas a modelos ni ejecución del gateway. Consulta el [registro detallado de la prueba Pi 2](README_PI2.md#pre-release-wheel-candidate-hardware-test-0231-2026-11-16) y el [registro de publicación](docs/release-v0.23.1.md).

## Actualizar una instalación de Pi2

El método depende del tipo de instalación:

- **`hermes-iot` no tiene subcomando `update`**: solo admite `hermes-iot setup --profile ...` y `hermes-iot profile show`; `hermes-iot update` falla con `invalid choice: 'update'`.
- **Instalación desde código fuente (git clone)**: usa `hermes update --check --branch pi2-lite` para previsualizar, `hermes update --branch pi2-lite --backup` para actualizar y vuelve a ejecutar el instalador de perfil.
- **Instalación desde wheel de PyPI**: no tiene checkout `.git`, así que `hermes update` responde `Not a git repository — cannot check for updates.`; actualiza con pip dentro del virtualenv:

```bash
source ~/.hermes-venv/bin/activate
python -m pip install --upgrade 'hermes-agent-iot[minimal]'
python -m pip check
hermes --version
```

Sustituye `minimal` por el perfil instalado (`iot`, `rag` o `full`); se recomienda un venv nuevo al cambiar de versión.

### Actualización desde código fuente

Mantén siempre las actualizaciones ancladas a la rama `pi2-lite`:

```bash
cd ~/hermes-agent-iot
source ~/.hermes-venv/bin/activate

git status --short
git switch pi2-lite
git fetch origin pi2-lite
git merge --ff-only origin/pi2-lite

bash setup-pi2-minimal.sh --profile minimal
```

Sustituye `minimal` por el perfil instalado originalmente. En el release IoT 0.20.4 y posteriores, un `hermes update` sin argumentos detecta la distribución `hermes-agent-iot` y usa `pi2-lite` por defecto; un `--branch pi2-lite` explícito sigue siendo útil en automatización para auditabilidad. Vuelve a ejecutar el instalador de perfil tras una actualización de código fuente.

## Hoja de ruta

- [x] Ruta de instalación Raspberry Pi 2 / ARMv7
- [x] Perfil de dependencias de bajos recursos
- [x] Perfil de dependencias IoT
- [x] Ruta de integración MQTT / Home Assistant
- [x] Paquete PyPI público
- [x] Validación física en Raspberry Pi 2
- [ ] Abstracción GPIO
- [ ] Abstracción de dispositivos I2C
- [ ] Control PWM / servos
- [ ] Framework de plugins de sensores
- [ ] Framework de habilidades de robótica
- [ ] Puente MQTT ESP32
- [ ] Matriz de validación Raspberry Pi 3 / 4 / 5

## Instalación de escritorio / servidor upstream

Hermes Agent IoT está orientado principalmente a Raspberry Pi y despliegues edge. Para uso general de escritorio o servidor, instala el Hermes Agent upstream.

### Windows (PowerShell nativo)

```powershell
iex (irm https://hermesagent.com/install.ps1)
```

El instalador de código fuente usa PM para Python 3.14, Node.js, npm, pnpm,
ripgrep, FFmpeg y las dependencias de Python. Si falta Git, descarga el archivo
verificado de Git for Windows en el almacén de Hermes, sin reemplazar el Git
del sistema. MSIX/App Installer es una distribución separada.

> **Android / Termux:** Hay un paquete APT en pruebas para dispositivos aarch64. Incluye Python, Node.js y la TUI. Sigue la [guía de Termux](https://hermesagent.com/docs/getting-started/termux), no el script de instalación para escritorio y servidor.
>
> **Windows:** Windows nativo es totalmente compatible — el comando de PowerShell de arriba instala todo. Si prefieres usar WSL2, el comando de Linux también funciona allí. La instalación nativa de Windows se encuentra en `%LOCALAPPDATA%\hermes`; WSL2 instala en `~/.hermes` como en Linux.

Estos instaladores upstream no instalan los perfiles específicos de Pi2 ni el empaquetado IoT de este fork.

## Acerca de Hermes Agent

Hermes Agent es el agente de IA con mejora continua desarrollado por [Nous Research](https://nousresearch.com). Ofrece una interfaz de terminal, aprendizaje y memoria persistentes, automatizaciones programadas, subagentes, múltiples backends de ejecución, gateways de mensajería y soporte para múltiples proveedores de LLM.

Hermes Agent IoT no reemplaza al proyecto upstream. Adapta esa base para Raspberry Pi 2, ARMv7, nodos edge de bajos recursos, entornos MQTT/Home Assistant e integraciones futuras de robótica.

## Licencia y atribución

Hermes Agent IoT deriva de [NousResearch/hermes-agent](https://github.com/NousResearch/hermes-agent) y sigue la [Licencia MIT](LICENSE) de este repositorio. Conserva el copyright y la atribución del upstream al redistribuir trabajos derivados.

📖 **[Documentación completa →](https://hermesagent.com/docs/)**

---

## Evita la colección de claves API — Nous Portal

Hermes funciona con cualquier proveedor que quieras — eso no cambiará. Pero si prefieres no recopilar cinco claves API separadas para el modelo, búsqueda web, generación de imágenes, TTS y un navegador en la nube, **[Nous Portal](https://portal.nousresearch.com)** las cubre todas bajo una sola suscripción:

- **Más de 300 modelos** — elige cualquiera con `/model <nombre>`
- **Tool Gateway** — búsqueda web, generación de imágenes (FAL), texto a voz (OpenAI), navegador en la nube (Browser Use), todo enrutado a través de tu suscripción. Sin cuentas adicionales.

Un comando desde una instalación nueva:

```bash
hermes setup --portal
```

Esto te autentica vía OAuth, establece Nous como tu proveedor y activa el Tool Gateway. Comprueba qué está conectado en cualquier momento con `hermes portal info`. Detalles completos en la [página de documentación del Tool Gateway](https://hermesagent.com/docs/user-guide/features/tool-gateway).

Puedes seguir usando tus propias claves por herramienta cuando quieras — el gateway es por backend, no todo o nada.

---

## Referencia rápida: CLI vs Mensajería

Hermes tiene dos puntos de entrada: inicia la interfaz de terminal con `hermes`, o ejecuta el gateway y habla con él desde Telegram, Discord, Slack, WhatsApp, Signal o Email. Una vez en una conversación, muchos comandos de barra son compartidos entre ambas interfaces.

| Acción                              | CLI                                           | Plataformas de mensajería                                                         |
| ----------------------------------- | --------------------------------------------- | --------------------------------------------------------------------------------- |
| Empezar a chatear                   | `hermes`                                      | Ejecuta `hermes gateway setup` + `hermes gateway start`, luego envía un mensaje al bot |
| Nueva conversación                  | `/new` o `/reset`                             | `/new` o `/reset`                                                                 |
| Cambiar modelo                      | `/model [proveedor:modelo]`                   | `/model [proveedor:modelo]`                                                       |
| Establecer personalidad             | `/personality [nombre]`                       | `/personality [nombre]`                                                           |
| Reintentar o deshacer último turno  | `/retry`, `/undo`                             | `/retry`, `/undo`                                                                 |
| Comprimir contexto / ver uso        | `/compress`, `/usage`, `/insights [--days N]` | `/compress`, `/usage`, `/insights [days]`                                         |
| Explorar habilidades                | `/skills` o `/<nombre-habilidad>`             | `/<nombre-habilidad>`                                                             |
| Interrumpir trabajo actual          | `Ctrl+C` o enviar un nuevo mensaje            | `/stop` o enviar un nuevo mensaje                                                 |
| Estado específico de plataforma     | `/platforms`                                  | `/status`, `/sethome`                                                             |

Para las listas de comandos completas, consulta la [guía de CLI](https://hermesagent.com/docs/user-guide/cli) y la [guía del Gateway de Mensajería](https://hermesagent.com/docs/user-guide/messaging).

---

## Documentación

Toda la documentación está en **[hermesagent.com/docs](https://hermesagent.com/docs/)**:

| Sección                                                                                             | Contenido                                                    |
| --------------------------------------------------------------------------------------------------- | ------------------------------------------------------------ |
| [Inicio rápido](https://hermesagent.com/docs/getting-started/quickstart)              | Instalar → configurar → primera conversación en 2 minutos   |
| [Uso de CLI](https://hermesagent.com/docs/user-guide/cli)                             | Comandos, atajos de teclado, personalidades, sesiones        |
| [Configuración](https://hermesagent.com/docs/user-guide/configuration)               | Archivo de configuración, proveedores, modelos, todas las opciones |
| [Gateway de Mensajería](https://hermesagent.com/docs/user-guide/messaging)           | Telegram, Discord, Slack, WhatsApp, Signal, Home Assistant   |
| [Seguridad](https://hermesagent.com/docs/user-guide/security)                        | Aprobación de comandos, emparejamiento por DM, aislamiento en contenedor |
| [Herramientas y Toolsets](https://hermesagent.com/docs/user-guide/features/tools)   | Más de 40 herramientas, sistema de toolsets, backends de terminal |
| [Sistema de Habilidades](https://hermesagent.com/docs/user-guide/features/skills)   | Memoria procedimental, Skills Hub, creación de habilidades   |
| [Memoria](https://hermesagent.com/docs/user-guide/features/memory)                   | Memoria persistente, perfiles de usuario, mejores prácticas  |
| [Integración MCP](https://hermesagent.com/docs/user-guide/features/mcp)              | Conecta cualquier servidor MCP para capacidades extendidas   |
| [Programación Cron](https://hermesagent.com/docs/user-guide/features/cron)           | Tareas programadas con entrega a plataforma                  |
| [Archivos de Contexto](https://hermesagent.com/docs/user-guide/features/context-files) | Contexto de proyecto que da forma a cada conversación      |
| [Arquitectura](https://hermesagent.com/docs/developer-guide/architecture)            | Estructura del proyecto, bucle del agente, clases principales |
| [Contribuir](https://hermesagent.com/docs/developer-guide/contributing)              | Configuración de desarrollo, proceso de PR, estilo de código |
| [Referencia de CLI](https://hermesagent.com/docs/reference/cli-commands)             | Todos los comandos y flags                                   |
| [Variables de Entorno](https://hermesagent.com/docs/reference/environment-variables) | Referencia completa de variables de entorno                  |

---

## Migración desde OpenClaw

Si vienes de OpenClaw, Hermes puede importar automáticamente tu configuración, memorias, habilidades y claves API.

**Durante la configuración inicial:** El asistente de configuración (`hermes setup`) detecta automáticamente `~/.openclaw` y ofrece migrar antes de que comience la configuración.

**En cualquier momento después de instalar:**

```bash
hermes plugins install agent-importers  # una vez: OpenClaw, Claude Code, Codex y Cursor
hermes claw migrate              # Migración interactiva (preset completo)
hermes claw migrate --dry-run    # Vista previa de qué se migraría
hermes claw migrate --preset user-data   # Migrar sin secretos
hermes claw migrate --overwrite  # Sobreescribir conflictos existentes
```

Qué se importa:

- **SOUL.md** — archivo de personalidad
- **Memorias** — entradas de MEMORY.md y USER.md
- **Habilidades** — habilidades creadas por el usuario → `~/.hermes/skills/openclaw-imports/`
- **Lista de comandos permitidos** — patrones de aprobación
- **Configuración de mensajería** — configuración de plataformas, usuarios permitidos, directorio de trabajo
- **Claves API** — secretos en lista de permitidos (Telegram, OpenRouter, OpenAI, Anthropic, ElevenLabs)
- **Assets de TTS** — archivos de audio del espacio de trabajo
- **Instrucciones del espacio de trabajo** — AGENTS.md (con `--workspace-target`)

Consulta `hermes claw migrate --help` para todas las opciones, o usa la habilidad `openclaw-migration` para una migración guiada interactiva por el agente con vistas previas de dry-run.

---

## Contribuir

¡Las contribuciones son bienvenidas! Consulta la [Guía de Contribución](CONTRIBUTING.es.md) para la configuración del desarrollo, el estilo de código y el proceso de PR.

La configuración de PM, el entorno de pruebas con Python 3.14 y los comandos
de verificación están en [Development Setup](CONTRIBUTING.md#development-setup).

---

## Comunidad

- 💬 [Discord](https://discord.gg/NousResearch)
- 📚 [Skills Hub](https://agentskills.io)
- 🐛 [Issues](https://github.com/NousResearch/hermes-agent/issues)
- 🔌 [computer-use-linux](https://github.com/avifenesh/computer-use-linux) — Servidor MCP de control de escritorio Linux para Hermes y otros hosts MCP, con árboles de accesibilidad AT-SPI, entrada Wayland/X11, capturas de pantalla y targeting de ventanas del compositor.
- 🔌 [HermesClaw](https://github.com/AaronWong1999/hermesclaw) — Puente WeChat comunitario: Ejecuta Hermes Agent y OpenClaw en la misma cuenta de WeChat.

---

## Licencia

MIT — ver [LICENSE](LICENSE).

Upstream Hermes Agent está desarrollado por [Nous Research](https://nousresearch.com); Hermes Agent IoT es un fork independiente mantenido por [matttest0080-prog](https://github.com/matttest0080-prog).
