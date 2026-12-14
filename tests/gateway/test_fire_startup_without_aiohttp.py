"""The gateway's boot path imports the cron-fire startup budget, not the aiohttp webhook surface.

``gateway/run_bootstrap.py`` imports ``gateway/cron_fire.py`` to build the control socket's ``cron-fire``
verb, so whatever ``cron_fire`` imports at module level becomes a gateway startup requirement.
``cron_fire`` imports ``FIRE_STARTUP_WAIT_SECONDS`` and ``startup_verdict`` from
``gateway/platforms/api_server_fire_startup.py``, which used to import ``aiohttp`` eagerly. aiohttp is
only pinned in the base environment for ``python_version >= '3.14'`` (upstream's marker), so on Python
3.13 a ``[minimal]`` install started the gateway and died with::

    ERROR gateway.run: Control socket startup failed; the gateway cannot start without it: No module named 'aiohttp'
    RuntimeError: gateway session bootstrap control listener unavailable

The module must stay importable without aiohttp; the webhook handler imports it lazily when it runs.
"""

import subprocess
import sys
import textwrap

_PROBE = textwrap.dedent(
    """
    import importlib.abc
    import sys

    class _NoAiohttp(importlib.abc.MetaPathFinder):
        def find_spec(self, name, path=None, target=None):
            if name == "aiohttp" or name.startswith("aiohttp."):
                raise ModuleNotFoundError(f"No module named {name!r}", name=name)
            return None

    sys.meta_path.insert(0, _NoAiohttp())

    import gateway.cron_fire  # noqa: F401  (the gateway's control-socket import)
    from gateway.platforms.api_server_fire_startup import FIRE_STARTUP_WAIT_SECONDS, startup_verdict

    assert FIRE_STARTUP_WAIT_SECONDS == 7.0, FIRE_STARTUP_WAIT_SECONDS
    assert startup_verdict(object()) is True
    assert startup_verdict(type("R", (), {"_running": False})()) is None
    assert startup_verdict(type("R", (), {"_draining": True})()) is False
    print("ok")
    """
)


def test_cron_fire_startup_imports_without_aiohttp():
    proc = subprocess.run([sys.executable, "-c", _PROBE], capture_output=True, text=True, timeout=180, check=False)
    assert proc.returncode == 0, proc.stderr
    assert proc.stdout.strip().endswith("ok")
