"""Tests for the opt-in Klipper / Moonraker bundled plugin."""

from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from types import SimpleNamespace

import pytest

from hermes_sdk import HookContext, ToolCall, tool
from hermes_sdk.commands import Skill
from hermes_sdk.hooks import RequestApproval, ToolBlock, ToolProposed
from plugins.klipper import guard_tool_call, klipper_control, klipper_status, moonraker, plugin


PLUGIN_DIR = Path(__file__).resolve().parents[2] / "plugins" / "klipper"


class _Settings:
    def __init__(self, values):
        self._values = values

    def get(self, key, default=None):
        return self._values.get(key, default)


class _Secrets:
    def __init__(self, api_key):
        self._api_key = api_key

    def get(self, name):
        assert name == "MOONRAKER_API_KEY"
        return self._api_key


def _invocation(url=None, *, api_key=None, timeout=8, cron=None):
    settings = _Settings({
        "moonraker_url": url if url is not None else "http://127.0.0.1:9",
        "timeout_seconds": timeout,
    })
    services = SimpleNamespace(settings=settings, secrets=_Secrets(api_key))
    tool_ctx = ToolCall("test-session", _services=services)
    session = None if cron is False else SimpleNamespace(cron=cron)
    hook_ctx = HookContext("klipper", _services=services, _session=session)
    return tool_ctx, hook_ctx


def _proposed(action, tool_name="klipper_control"):
    return ToolProposed(tool_name=tool_name, args={"action": action})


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
    ctx, _hook = _invocation(url)
    result = json.loads(klipper_status(ctx))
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
    ctx, _hook = _invocation(url)
    result = json.loads(klipper_control(ctx, action))
    assert result["ok"] is True
    assert result["action"] == action
    method, path, _headers, body = state["calls"][-1]
    assert method == "POST"
    assert path == moonraker.CONTROL_ENDPOINTS[action]
    assert json.loads(body) == {}


def test_control_normalises_action_case(moonraker_server):
    url, _state = moonraker_server
    result = json.loads(moonraker.control(" PAUSE ", url))
    assert result["ok"] is True
    assert result["action"] == "pause"


def test_api_key_is_sent_in_header_and_redacted_from_errors(moonraker_server):
    url, state = moonraker_server
    secret = "moonraker-secret-value"
    ctx, _hook = _invocation(url, api_key=secret)
    assert json.loads(klipper_status(ctx))["ok"] is True
    assert state["calls"][-1][2]["X-Api-Key"] == secret

    state["fail"] = 500
    state["error_body"] = f"boom {secret}"
    result = json.loads(klipper_status(ctx))
    assert result["ok"] is False
    assert "HTTP 500" in result["error"]
    assert secret not in result["error"]


def test_control_rejects_unknown_action_without_a_request(moonraker_server):
    url, state = moonraker_server
    result = json.loads(moonraker.control("emergency_stop", url))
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
    ctx, _hook = _invocation(url)
    result = json.loads(klipper_status(ctx))
    assert result["ok"] is False
    assert "Moonraker URL" in result["error"]


def test_pre_tool_call_requires_approval_and_cancel_is_unique(moonraker_server):
    url, _state = moonraker_server
    _ctx, hook = _invocation(url)
    pause = guard_tool_call(hook, _proposed("pause"))
    assert isinstance(pause, RequestApproval)
    assert pause.rule_key == f"klipper_control:pause:{url}"
    assert "pause" in (pause.message or "") and url in (pause.message or "")
    cancel1 = guard_tool_call(hook, _proposed("cancel"))
    cancel2 = guard_tool_call(hook, _proposed("cancel"))
    assert isinstance(cancel1, RequestApproval) and isinstance(cancel2, RequestApproval)
    assert cancel1.rule_key != cancel2.rule_key
    assert guard_tool_call(hook, _proposed("", tool_name="klipper_status")) is None
    assert guard_tool_call(hook, _proposed("gcode")) is None


def test_pre_tool_call_blocks_control_during_cron(moonraker_server):
    url, _state = moonraker_server
    ctx, hook = _invocation(url, cron=object())
    result = guard_tool_call(hook, _proposed("pause"))
    assert isinstance(result, ToolBlock)
    assert "cron" in result.message
    assert klipper_status(ctx)


def test_pre_tool_call_blocks_when_session_context_is_unavailable(moonraker_server):
    url, _state = moonraker_server
    _ctx, hook = _invocation(url, cron=False)
    result = guard_tool_call(hook, _proposed("pause"))
    assert isinstance(result, ToolBlock)
    assert "context" in result.message


def test_plugin_declares_sdk_tools_hook_and_skill():
    tools = {tool.name: tool for tool in plugin.tools}
    assert set(tools) == {"klipper_status", "klipper_control"}
    assert all(declared.toolset == "klipper" for declared in tools.values())
    assert [sub.hook.name for sub in plugin.subscriptions] == ["pre_tool_call"]
    assert plugin.subscriptions[0].hook is tool.before_call
    skills = [item for item in plugin.extensions if isinstance(item, Skill)]
    assert [(item.name, item.resolve(PLUGIN_DIR)) for item in skills] == [
        ("klipper-print", PLUGIN_DIR / "skills" / "klipper-print" / "SKILL.md")
    ]
    control_schema = tools["klipper_control"].schema
    action = control_schema["parameters"]["properties"]["action"]
    assert action["enum"] == ["pause", "resume", "cancel"]


def test_status_tool_reports_unreachable_default_url_as_json_error():
    ctx, _hook = _invocation()
    result = json.loads(klipper_status(ctx))
    assert result["ok"] is False
    assert "Moonraker" in result["error"]
