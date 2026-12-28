"""Tests for the opt-in Klipper / Moonraker bundled plugin."""

from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

from plugins.klipper import moonraker
from plugins.klipper import register as register_plugin


PLUGIN_DIR = Path(__file__).resolve().parents[2] / "plugins" / "klipper"


class _Ctx:
    def __init__(self, url=None, *, api_key=None, timeout=8, cron=None):
        self.settings = {
            "moonraker_url": url if url is not None else "http://127.0.0.1:9",
            "timeout_seconds": timeout,
        }
        self.api_key = api_key
        self.cron = cron
        self.tools = []
        self.hooks = []
        self.skills = []

    def get_config(self, key, default=None):
        return self.settings.get(key, default)

    def declared_secret(self, name):
        assert name == "MOONRAKER_API_KEY"
        return self.api_key

    def current_cron_execution(self):
        return self.cron

    def register_tool(self, **kwargs):
        self.tools.append(kwargs)

    def register_hook(self, name, callback):
        self.hooks.append((name, callback))

    def register_skill(self, name, path):
        self.skills.append((name, Path(path)))


@pytest.fixture
def moonraker_server():
    state = {"calls": [], "fail": None, "error_body": ""}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def _reply(self, code, payload):
            body = payload if isinstance(payload, bytes) else json.dumps(payload).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            state["calls"].append(("GET", self.path, dict(self.headers)))
            if state["fail"]:
                return self._reply(state["fail"], state["error_body"].encode())
            if self.path.startswith("/printer/objects/query"):
                return self._reply(200, {"result": {"status": {
                    "print_stats": {"state": "printing", "filename": "benchy.gcode",
                                    "print_duration": 123.4, "total_duration": 130.0},
                    "virtual_sdcard": {"progress": 0.425},
                    "heater_bed": {"temperature": 60.0, "target": 60.0},
                    "extruder": {"temperature": 210.1, "target": 210.0},
                }}})
            return self._reply(404, {"error": {"message": "not found"}})

        def do_POST(self):
            length = int(self.headers.get("Content-Length") or 0)
            body = self.rfile.read(length)
            state["calls"].append(("POST", self.path, dict(self.headers), body))
            if state["fail"]:
                return self._reply(state["fail"], state["error_body"].encode())
            if self.path in moonraker.CONTROL_ENDPOINTS.values():
                return self._reply(200, {"result": "ok"})
            return self._reply(404, {"error": {"message": "not found"}})

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}", state
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


def test_status_summarizes_moonraker_objects(moonraker_server):
    url, state = moonraker_server
    result = json.loads(moonraker.status(_Ctx(url)))
    assert result["ok"] is True
    assert result["state"] == "printing"
    assert result["filename"] == "benchy.gcode"
    assert result["progress_percent"] == 42.5
    assert result["print_duration_s"] == 123.4
    assert result["temperatures_c"] == {
        "bed": {"current": 60.0, "target": 60.0},
        "extruder": {"current": 210.1, "target": 210.0},
    }
    method, path, _headers = state["calls"][0]
    assert method == "GET"
    assert path.startswith("/printer/objects/query?")
    assert "print_stats" in path and "heater_bed" in path


@pytest.mark.parametrize("action", ["pause", "resume", "cancel"])
def test_control_posts_only_the_selected_print_endpoint(moonraker_server, action):
    url, state = moonraker_server
    result = json.loads(moonraker.control(_Ctx(url), {"action": f" {action.upper()} "}))
    assert result["ok"] is True
    assert result["action"] == action
    method, path, _headers, body = state["calls"][-1]
    assert method == "POST"
    assert path == moonraker.CONTROL_ENDPOINTS[action]
    assert json.loads(body) == {}


def test_api_key_is_sent_in_header_and_redacted_from_errors(moonraker_server):
    url, state = moonraker_server
    secret = "moonraker-secret-value"
    ctx = _Ctx(url, api_key=secret)
    assert json.loads(moonraker.status(ctx))["ok"] is True
    assert state["calls"][-1][2]["X-Api-Key"] == secret

    state["fail"] = 500
    state["error_body"] = f"boom {secret}"
    result = json.loads(moonraker.status(ctx))
    assert result["ok"] is False
    assert "HTTP 500" in result["error"]
    assert secret not in result["error"]


def test_control_rejects_unknown_action_without_a_request(moonraker_server):
    url, state = moonraker_server
    result = json.loads(moonraker.control(_Ctx(url), {"action": "emergency_stop"}))
    assert result["ok"] is False
    assert "pause, resume, cancel" in result["error"]
    assert state["calls"] == []


@pytest.mark.parametrize("url", [
    "file:///etc/passwd",
    "http://user:pass@127.0.0.1:7125",
    "http://127.0.0.1:7125/?x=1",
    "http://127.0.0.1:7125/#frag",
    "http://127.0.0.1:7125/a/../b",
    "",
])
def test_invalid_urls_are_rejected(url):
    result = json.loads(moonraker.status(_Ctx(url)))
    assert result["ok"] is False
    assert "Moonraker URL" in result["error"]


def test_pre_tool_call_requires_approval_and_cancel_is_unique(moonraker_server):
    url, _state = moonraker_server
    ctx = _Ctx(url)
    pause = moonraker.pre_tool_call(ctx, tool_name="klipper_control", args={"action": "pause"})
    assert pause["action"] == "approve"
    assert pause["rule_key"] == f"klipper_control:pause:{url}"
    assert "pause" in pause["message"] and url in pause["message"]
    cancel1 = moonraker.pre_tool_call(ctx, tool_name="klipper_control", args={"action": "cancel"})
    cancel2 = moonraker.pre_tool_call(ctx, tool_name="klipper_control", args={"action": "cancel"})
    assert cancel1["action"] == "approve"
    assert cancel1["rule_key"] != cancel2["rule_key"]
    assert moonraker.pre_tool_call(ctx, tool_name="klipper_status", args={}) is None
    assert moonraker.pre_tool_call(ctx, tool_name="klipper_control", args={"action": "gcode"}) is None


def test_pre_tool_call_blocks_control_during_cron(moonraker_server):
    url, _state = moonraker_server
    ctx = _Ctx(url, cron=object())
    result = moonraker.pre_tool_call(ctx, tool_name="klipper_control", args={"action": "pause"})
    assert result["action"] == "block"
    assert "cron" in result["message"]
    assert moonraker.status(ctx)


def test_register_wires_tools_hook_and_skill():
    ctx = _Ctx()
    register_plugin(ctx)
    assert {tool["name"] for tool in ctx.tools} == {"klipper_status", "klipper_control"}
    assert all(tool["toolset"] == "klipper" for tool in ctx.tools)
    assert [name for name, _cb in ctx.hooks] == ["pre_tool_call"]
    assert ctx.skills == [("klipper-print", PLUGIN_DIR / "skills" / "klipper-print" / "SKILL.md")]
    assert ctx.skills[0][1].is_file()
    handlers = {tool["name"]: tool["handler"] for tool in ctx.tools}
    assert json.loads(handlers["klipper_status"]({}))["ok"] is False  # unreachable default URL is an error JSON, not a raise
