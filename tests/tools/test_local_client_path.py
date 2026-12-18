"""The daemon's hermes CLI remains reachable without shadowing a bound client's tools."""
import os

import pytest

from agent.session_client_env import client_env_scope
from terminal_backends import local


@pytest.mark.parametrize("client_env,local_attach", [(None, True), ({}, True), ({"PATH": "client"}, True), ({}, False)])
def test_hermes_cli_directory_is_a_fallback_for_bound_sessions(tmp_path, monkeypatch, client_env, local_attach):
    client = str(tmp_path / "client")
    runtime = str(tmp_path / "runtime")
    monkeypatch.setattr(local, "_resolve_hermes_bin_dir", lambda: runtime)
    monkeypatch.setattr(local, "_HERMES_BIN_DIR_IS_PAYLOAD", False)
    with client_env_scope(client_env, local=local_attach):
        actual = local._prepend_hermes_bin_dir(client).split(os.pathsep)
    assert actual == ([runtime, client] if client_env is None else [client, runtime])
    assert local._prepend_hermes_bin_dir(client).split(os.pathsep) == [runtime, client]


def test_payload_launcher_precedence_is_not_weakened(tmp_path, monkeypatch):
    client, payload = str(tmp_path / "client"), str(tmp_path / "payload")
    monkeypatch.setattr(local, "_resolve_hermes_bin_dir", lambda: payload)
    monkeypatch.setattr(local, "_HERMES_BIN_DIR_IS_PAYLOAD", True)
    with client_env_scope({"PATH": client}):
        assert local._prepend_hermes_bin_dir(client).split(os.pathsep) == [payload, client]


def test_user_tools_first_falls_back_when_pm_has_no_store_target(monkeypatch):
    """Pi 2 (armv7l) has no PM store target: PATH setup must not crash the terminal tool."""
    import pm.user_facing

    def unsupported(path):
        raise RuntimeError("unsupported architecture: armv7l")

    monkeypatch.setattr(pm.user_facing, "user_facing_path", unsupported)
    path = "/usr/local/bin:/usr/bin:/bin"
    assert local._user_tools_first(path) == path
