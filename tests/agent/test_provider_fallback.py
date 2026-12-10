"""Tests for ordered provider fallback chain (salvage of PR #1761).

Extends the single-fallback tests in test_fallback_model.py to cover
the new list-based ``fallback_providers`` config format and chain
advancement through multiple providers.
"""

from unittest.mock import MagicMock, patch

import pytest

from agent.error_classifier import FailoverReason
from run_agent import AIAgent


def _make_agent(fallback_model=None):
    """Create a minimal AIAgent with optional fallback config."""
    with (
        patch("tools.schemas.get_tool_definitions", return_value=[]),
        patch("tools.schemas.check_toolset_requirements", return_value={}),
        patch("agent.process_bootstrap.OpenAI"),
    ):
        agent = AIAgent(
            api_key="test-key",
            base_url="https://openrouter.ai/api/v1",
            quiet_mode=True,
            skip_context_files=True,
            skip_memory=True,
            fallback_model=fallback_model,
        )
        agent.client = MagicMock()
        return agent


def _mock_client(base_url="https://openrouter.ai/api/v1", api_key="fb-key"):
    mock = MagicMock()
    mock.base_url = base_url
    mock.api_key = api_key
    return mock


# ── Chain initialisation ──────────────────────────────────────────────────


class TestFallbackChainInit:



    def test_invalid_entries_filtered(self):
        fbs = [
            {"provider": "openai", "model": "gpt-4o"},
            {"provider": "", "model": "glm-4.7"},
            {"provider": "zai"},
            "not-a-dict",
        ]
        agent = _make_agent(fallback_model=fbs)
        assert len(agent._fallback_chain) == 1
        assert agent._fallback_chain[0]["provider"] == "openai"


    def test_invalid_dict_no_provider(self):
        agent = _make_agent(fallback_model={"model": "gpt-4o"})
        assert agent._fallback_chain == []


# ── Chain advancement ─────────────────────────────────────────────────────






class TestFallbackChainAdvancement:
    def test_exhausted_returns_false(self):
        agent = _make_agent(fallback_model=None)
        assert agent._try_activate_fallback() is False

    def test_advances_index(self):
        fbs = [
            {"provider": "openai", "model": "gpt-4o"},
            {"provider": "zai", "model": "glm-4.7"},
        ]
        agent = _make_agent(fallback_model=fbs)
        with patch("agent.auxiliary_client.resolve_provider_client",
                    return_value=(_mock_client(), "gpt-4o")):
            assert agent._try_activate_fallback() is True
            assert agent._fallback_index == 1
            assert agent.model == "gpt-4o"
            assert agent._fallback_activated is True


    @patch("time.monotonic", return_value=1000.0)
    def test_records_sequential_switches_in_order(self, _clock):
        agent = _make_agent(
            fallback_model=[
                {"provider": "zai", "model": "glm-5.2"},
                {"provider": "deepseek", "model": "deepseek-v4-flash"},
            ],
        )
        agent.model = "gpt-5.6-sol"
        agent.provider = "openai-codex"
        shown = []
        agent.status_callback = lambda kind, text: shown.append((kind, str(text)))
        clients = [
            _mock_client(base_url="https://api.z.ai/v1"),
            _mock_client(base_url="https://api.deepseek.com/v1"),
        ]
        with patch(
            "agent.auxiliary_client.resolve_provider_client",
            side_effect=[(clients[0], "glm-5.2"), (clients[1], "deepseek-v4-flash")],
        ):
            # The error handler records the provider's words while the failing route's key is still on the
            # agent; the switch for that reason quotes them, the echoed key masked by value.
            from agent.fallback_notice import record_fallback_trigger
            agent.api_key = "opaque-primary-credential-9f3"
            record_fallback_trigger(agent, FailoverReason.rate_limit,
                                    "HTTP 429: quota exceeded; credential opaque-primary-credential-9f3 rejected")
            assert agent._try_activate_fallback(FailoverReason.rate_limit) is True
            # Shown at the switch, before the fallback model is called: not held for the turn's end.
            assert len(shown) == 1
            assert agent._try_activate_fallback(FailoverReason.overloaded) is True

        # One user-visible notice per switch, in order, each naming from/to, on its own status kind so a
        # messaging adapter's next lifecycle line cannot edit it away.
        assert [kind for kind, _ in shown] == ["fallback", "fallback"]
        texts = [text for _, text in shown]
        assert "gpt-5.6-sol" in texts[0] and "glm-5.2" in texts[0]
        assert "quota exceeded" in texts[0] and "opaque-primary-credential-9f3" not in texts[0]
        # The second switch had no recorded error of its own: it never borrows the first one's.
        assert "glm-5.2" in texts[1] and "deepseek-v4-flash" in texts[1] and "quota" not in texts[1]
        assert not getattr(agent, "_pending_fallback_notice", None)

    def test_skips_unconfigured_provider_to_next(self):
        """If resolve_provider_client returns None, skip to next in chain."""
        fbs = [
            {"provider": "broken", "model": "nope"},
            {"provider": "openai", "model": "gpt-4o"},
        ]
        agent = _make_agent(fallback_model=fbs)
        with patch("agent.auxiliary_client.resolve_provider_client") as mock_rpc:
            mock_rpc.side_effect = [
                (None, None),                    # broken provider
                (_mock_client(), "gpt-4o"),       # fallback succeeds
            ]
            assert agent._try_activate_fallback(FailoverReason.rate_limit) is True
            assert agent.model == "gpt-4o"
            assert agent._fallback_index == 2
            assert agent._rate_limit_backoff_count == 1

    def test_activation_counts_once_with_classifier_reason(self, monkeypatch):
        """A skipped candidate is not an activation; the one that binds records its FailoverReason."""
        from hermes_cli.observability import shared_metrics_events
        from hermes_cli.observability.shared_metrics_fields import fallback_fields

        calls = []
        monkeypatch.setattr(shared_metrics_events, "record_fallback", lambda **kw: calls.append(kw))
        agent = _make_agent(fallback_model=[
            {"provider": "broken", "model": "nope"}, {"provider": "zai", "model": "glm-5.2"},
        ])
        agent.provider = "nous"
        with patch("agent.auxiliary_client.resolve_provider_client",
                   side_effect=[(None, None), (_mock_client(base_url="https://api.z.ai/v1"), "glm-5.2")]):
            assert agent._try_activate_fallback(FailoverReason.rate_limit) is True

        assert [(kw["from_provider"], kw["to_provider"]) for kw in calls] == [("nous", "zai")]
        assert fallback_fields(**calls[0])["error_class"] == "rate_limit"

    def test_skips_provider_that_raises_to_next(self):
        """If resolve_provider_client raises, skip to next in chain."""
        fbs = [
            {"provider": "broken", "model": "nope"},
            {"provider": "openai", "model": "gpt-4o"},
        ]
        agent = _make_agent(fallback_model=fbs)
        with patch("agent.auxiliary_client.resolve_provider_client") as mock_rpc:
            mock_rpc.side_effect = [
                RuntimeError("auth failed"),
                (_mock_client(), "gpt-4o"),
            ]
            assert agent._try_activate_fallback() is True
            assert agent.model == "gpt-4o"

    def test_skips_candidate_below_profile_context_floor_without_runtime_pollution(self):
        # A pinned window below the tool-loop floor is refused before the binder moves the
        # runtime, so a rejected entry leaves nothing of itself on the agent.
        fbs = [
            {"provider": "openai", "model": "tiny-context", "context_length": 1_024},
            {"provider": "zai", "model": "large-enough", "context_length": 8_192},
        ]
        agent = _make_agent(fallback_model=fbs)
        agent._minimum_tool_context_length = 2_048
        tiny = _mock_client("https://tiny.example/v1")
        large = _mock_client("https://large.example/v1")
        probes = []

        def no_metadata_probe(*_args, **_kwargs):
            probes.append("probed")
            raise AssertionError("a pinned window must not probe provider metadata")

        with (
            patch(
                "agent.auxiliary_client.resolve_provider_client",
                side_effect=[(tiny, "tiny-context"), (large, "large-enough")],
            ),
            patch("agent.model_metadata.get_model_context_length", side_effect=no_metadata_probe),
        ):
            assert agent._try_activate_fallback() is True

        assert probes == []
        tiny.close.assert_called_once_with()
        assert agent.model == "large-enough"
        assert agent.provider == "zai"
        assert agent.context_compressor.context_length == 8_192
        assert agent._fallback_index == 2

    def test_activation_failure_rolls_back_runtime_before_chain_exhaustion(self):
        fbs = [{"provider": "openai", "model": "gpt-4o"}]
        agent = _make_agent(fallback_model=fbs)
        original_client = agent.client
        original_model = agent.model
        original_provider = agent.provider
        original_requested_provider = agent.requested_provider
        original_pool = agent._credential_pool
        agent._credential_pool_entry_id = "primary-entry"
        original_compressor_state = dict(vars(agent.context_compressor))
        original_primary_runtime = agent._primary_runtime
        original_transport_cache = {"primary": object()}
        agent._transport_cache = original_transport_cache
        original_client_kwargs = dict(agent._client_kwargs)
        original_cache_flags = (
            agent._use_prompt_caching,
            agent._use_native_cache_layout,
        )
        agent._anthropic_prompt_cache_policy = MagicMock(
            side_effect=RuntimeError("prompt cache policy failed")
        )

        with (
            patch(
                "agent.auxiliary_client.resolve_provider_client",
                return_value=(_mock_client("https://api.openai.com/v1"), "gpt-4o"),
            ),
            patch("agent.model_metadata.get_model_context_length", return_value=128_000),
        ):
            assert agent._try_activate_fallback() is False

        assert agent.model == original_model
        assert agent.provider == original_provider
        assert agent.requested_provider == original_requested_provider
        assert agent.client is original_client
        assert agent._credential_pool is original_pool
        assert agent._credential_pool_entry_id == "primary-entry"
        assert agent._primary_runtime is original_primary_runtime
        assert agent._transport_cache is original_transport_cache
        assert list(agent._transport_cache) == ["primary"]
        assert agent._client_kwargs == original_client_kwargs
        assert (
            agent._use_prompt_caching,
            agent._use_native_cache_layout,
        ) == original_cache_flags
        assert vars(agent.context_compressor) == original_compressor_state
        assert agent._fallback_activated is False
        assert agent._fallback_index == 1

    def test_rejected_candidate_restores_preconstruction_mutations_and_closes_owned_client(self):
        fbs = [{"provider": "openai", "model": "tiny-context", "context_length": 1_024}]
        agent = _make_agent(fallback_model=fbs)
        agent._minimum_tool_context_length = 2_048
        agent._reasoning_echo_flag = True
        candidate = _mock_client("https://tiny.example/v1")

        def construct_candidate(*_args, **_kwargs):
            agent._reasoning_echo_flag = False
            return candidate, "tiny-context"

        with patch(
            "agent.auxiliary_client.resolve_provider_client",
            side_effect=construct_candidate,
        ):
            assert agent._try_activate_fallback() is False

        assert agent._reasoning_echo_flag is True
        candidate.close.assert_called_once_with()
        assert agent._fallback_index == 1

    def test_fallback_prevalidation_honors_entry_context_length(self):
        fbs = [
            {
                "provider": "custom",
                "model": "tiny-model",
                "base_url": "http://pi2.local:11434/v1",
                "context_length": 8192,
            }
        ]
        agent = _make_agent(fallback_model=fbs)
        agent._minimum_tool_context_length = 2048

        def resolve_context(model, **kwargs):
            assert model == "tiny-model"
            assert kwargs["config_context_length"] == 8192
            return kwargs["config_context_length"]

        with (
            patch(
                "agent.auxiliary_client.resolve_provider_client",
                return_value=(
                    _mock_client("http://pi2.local:11434/v1"),
                    "tiny-model",
                ),
            ),
            patch(
                "agent.model_metadata.get_model_context_length",
                side_effect=resolve_context,
            ),
        ):
            assert agent._try_activate_fallback() is True

        assert agent._config_context_length == 8192
        assert agent.context_compressor.context_length == 8192

    def test_resolves_key_env_for_fallback_provider(self):
        fbs = [
            {
                "provider": "custom",
                "model": "fallback-model",
                "base_url": "https://fallback.example/v1",
                "key_env": "MY_FALLBACK_KEY",
            }
        ]
        agent = _make_agent(fallback_model=fbs)
        with (
            patch.dict("os.environ", {"MY_FALLBACK_KEY": "env-secret"}, clear=False),
            patch(
                "agent.auxiliary_client.resolve_provider_client",
                return_value=(
                    _mock_client(
                        base_url="https://fallback.example/v1",
                        api_key="env-secret",
                    ),
                    "fallback-model",
                ),
            ) as mock_rpc,
        ):
            assert agent._try_activate_fallback() is True
            assert mock_rpc.call_args.kwargs["explicit_api_key"] == "env-secret"


    def test_nous_anthropic_fallback_uses_the_messages_wire(self, monkeypatch):
        """Portal Claude fallbacks must not stay on chat_completions when the native wire is selected.

        ``resolve_provider_client`` still returns an OpenAI client for Nous;
        activation has to re-derive api_mode from the model and rebuild the
        Anthropic client — otherwise the turn POSTs /chat/completions. The wire
        is opt-in since 2026-09-06 (``nous.anthropic_wire``, see ``nous_api_mode``).
        """
        from hermes_cli import providers as _providers
        monkeypatch.setattr(_providers, "_nous_anthropic_wire", lambda: "native")
        portal = "https://inference-api.nousresearch.com/v1"
        fbs = [
            {
                "provider": "nous",
                "model": "anthropic/claude-opus-4.8",
            }
        ]
        agent = _make_agent(fallback_model=fbs)
        rebuilt = {"count": 0}

        def _fake_build(api_key, base_url, timeout=None, **kwargs):
            rebuilt["count"] += 1
            rebuilt["api_key"] = api_key
            rebuilt["base_url"] = base_url
            return MagicMock(name="anthropic-client")

        with (
            patch(
                "agent.chat_completion_helpers._fallback_entry_unavailable_without_network",
                return_value=None,
            ),
            patch(
                "agent.auxiliary_client.resolve_provider_client",
                return_value=(
                    _mock_client(base_url=portal, api_key="portal-jwt"),
                    "anthropic/claude-opus-4.8",
                ),
            ),
            patch(
                "hermes_cli.model_normalize.normalize_model_for_provider",
                side_effect=lambda m, p: m,
            ),
            patch(
                "agent.anthropic_adapter.build_anthropic_client",
                side_effect=_fake_build,
            ),
        ):
            assert agent._try_activate_fallback() is True

        assert agent.api_mode == "anthropic_messages"
        assert agent.provider == "nous"
        assert agent.model == "anthropic/claude-opus-4.8"
        assert agent.client is None
        assert rebuilt["count"] == 1
        assert rebuilt["api_key"] == "portal-jwt"
        assert rebuilt["base_url"] == portal
        assert agent._anthropic_client is not None

    def test_nous_non_anthropic_fallback_stays_on_chat_completions(self):
        portal = "https://inference-api.nousresearch.com/v1"
        fbs = [{"provider": "nous", "model": "hermes-4-405b"}]
        agent = _make_agent(fallback_model=fbs)
        with (
            patch(
                "agent.chat_completion_helpers._fallback_entry_unavailable_without_network",
                return_value=None,
            ),
            patch(
                "agent.auxiliary_client.resolve_provider_client",
                return_value=(
                    _mock_client(base_url=portal, api_key="portal-jwt"),
                    "hermes-4-405b",
                ),
            ),
            patch(
                "hermes_cli.model_normalize.normalize_model_for_provider",
                side_effect=lambda m, p: m,
            ),
            patch(
                "agent.anthropic_adapter.build_anthropic_client",
                side_effect=AssertionError("must not build Anthropic client"),
            ),
        ):
            assert agent._try_activate_fallback() is True

        assert agent.api_mode == "chat_completions"
        assert agent.client is not None

    @pytest.mark.parametrize("provider", ["xai-oauth", "xai"])
    def test_xai_oauth_fallback_sets_codex_responses(self, provider):
        """An xai / xai-oauth fallback must leave agent.api_mode as codex_responses.

        Regression for #54671 / #62881: both xAI providers serve the Responses
        API (like openai-codex) and the primary path pins them there, so the
        fallback wire must select ``codex_responses`` rather than defaulting to
        chat_completions (grok-4.5 does not match the GPT-5 heuristic).
        """
        fbs = [{"provider": provider, "model": "grok-4.5"}]
        agent = _make_agent(fallback_model=fbs)
        with (
            patch(
                "agent.chat_completion_helpers._fallback_entry_unavailable_without_network",
                return_value=None,
            ),
            patch(
                "agent.auxiliary_client.resolve_provider_client",
                return_value=(_mock_client(base_url="https://api.x.ai/v1"), "grok-4.5"),
            ),
        ):
            assert agent._try_activate_fallback() is True
            assert agent.provider == provider
            assert agent.api_mode == "codex_responses"

    @pytest.mark.parametrize(("provider", "shadow", "expected"), [
        ("grok", None, "codex_responses"), ("x-ai", None, "codex_responses"),
        ("grok-oauth", None, "codex_responses"), ("grok", "grok", "chat_completions"),
        # The client resolver falls back to the canonical name, so providers.xai owns grok too.
        ("grok", "xai", "chat_completions"),
    ])
    def test_xai_alias_fallback_selects_the_wire_of_the_provider_it_resolves_to(
            self, provider, shadow, expected, tmp_path, monkeypatch):
        """``grok`` / ``x-ai`` are xai to the router, so the fallback wire matches; a ``providers:``
        entry under the alias or its canonical name owns the route instead and keeps host detection."""
        import json
        home = tmp_path / "home"
        home.mkdir()
        monkeypatch.setenv("HERMES_HOME", str(home))
        if shadow:
            cfg = {"providers": {shadow: {"base_url": "https://relay.example/v1", "api_key": "k"}}}
            (home / "config.yaml").write_text(json.dumps(cfg), encoding="utf-8")
        agent = _make_agent(fallback_model=[{"provider": provider, "model": "grok-4.5"}])
        with (
            patch("agent.chat_completion_helpers._fallback_entry_unavailable_without_network", return_value=None),
            patch("agent.auxiliary_client.resolve_provider_client",
                  return_value=(_mock_client(base_url="https://relay.example/v1"), "grok-4.5")),
        ):
            assert agent._try_activate_fallback() is True
        assert (agent.provider, agent.api_mode) == (provider, expected)


# ── Pool-rotation vs fallback gating (#11314) ────────────────────────────


def _pool(n_entries: int, has_available: bool = True):
    """Make a minimal credential-pool stand-in for rotation-room checks."""
    pool = MagicMock()
    pool.entries.return_value = [MagicMock() for _ in range(n_entries)]
    pool.has_available.return_value = has_available
    return pool









# ── Skip-self dedup (#22548) ───────────────────────────────────────────────


class TestFallbackChainDedup:
    """A fallback chain entry that resolves to the current provider/model
    (or the same custom-provider base_url) must be skipped, not retried.
    Otherwise a misconfigured chain or two custom_providers entries pointing
    at the same shim loop the same failure. See issue #22548."""

    def test_skips_entry_matching_current_provider_and_model(self):
        """Chain has [same-as-current, real-fallback]; activate must skip
        the first and use the second."""
        fbs = [
            # First entry == current state. Should be skipped.
            {"provider": "openrouter", "model": "z-ai/glm-4.7"},
            # Second entry: real fallback.
            {"provider": "zai", "model": "glm-4.7"},
        ]
        agent = _make_agent(fallback_model=fbs)
        agent.provider = "openrouter"
        agent.model = "z-ai/glm-4.7"
        agent.base_url = "https://openrouter.ai/api/v1"

        # Stub out resolve_provider_client so we can assert which entry was
        # actually used — return a MagicMock client tagged with the provider.
        called = []
        def _resolve(provider, model=None, raw_codex=False, **kwargs):
            called.append((provider, model))
            return _mock_client(), model
        with patch("agent.auxiliary_client.resolve_provider_client", side_effect=_resolve):
            with patch("hermes_cli.model_normalize.normalize_model_for_provider", side_effect=lambda m, p: m):
                ok = agent._try_activate_fallback()

        assert ok is True
        # The first entry was skipped — only the second reached resolve.
        assert called == [("zai", "glm-4.7")], (
            f"expected fallback to skip same-state entry, got call order: {called}"
        )


    def test_returns_false_when_only_self_matching_entries(self):
        """A chain with only self-matching entries exhausts to False."""
        fbs = [
            {"provider": "openrouter", "model": "z-ai/glm-4.7"},
        ]
        agent = _make_agent(fallback_model=fbs)
        agent.provider = "openrouter"
        agent.model = "z-ai/glm-4.7"
        agent.base_url = "https://openrouter.ai/api/v1"

        with patch("agent.auxiliary_client.resolve_provider_client") as mock_resolve:
            ok = agent._try_activate_fallback()

        assert ok is False
        mock_resolve.assert_not_called()

    def test_allows_xai_api_fallback_from_xai_oauth_same_host_model(self):
        """xai-oauth and xai share api.x.ai but use different credentials.

        A spending-limit 403 on OAuth must still be able to fall over to the
        API-key provider even when both entries use the same model slug and
        base URL.  Blind base_url+model dedup incorrectly skipped that path.
        """
        fbs = [
            {
                "provider": "xai",
                "model": "grok-4.5",
                "base_url": "https://api.x.ai/v1",
            },
        ]
        agent = _make_agent(fallback_model=fbs)
        agent.provider = "xai-oauth"
        agent.model = "grok-4.5"
        agent.base_url = "https://api.x.ai/v1"

        called = []

        def _resolve(provider, model=None, raw_codex=False, **kwargs):
            called.append((provider, model))
            return _mock_client(base_url="https://api.x.ai/v1"), model

        with patch("agent.auxiliary_client.resolve_provider_client", side_effect=_resolve):
            with patch(
                "hermes_cli.model_normalize.normalize_model_for_provider",
                side_effect=lambda m, p: m,
            ):
                ok = agent._try_activate_fallback()

        assert ok is True
        assert called == [("xai", "grok-4.5")]
        assert agent.provider == "xai"
        assert agent.model == "grok-4.5"


# ── extra_body re-resolution on fallback activation (#75091) ─────────────


class TestFallbackExtraBodyReResolution:
    """Fallback activation must re-resolve extra_body key-scoped.

    The old provider's custom_providers-contributed extra_body keys are
    stale on the new backend and must be dropped; caller-provided
    request_overrides keys must survive; the fallback provider's own
    extra_body must be merged in (salvage of #75139).
    """

    OLD_URL = "https://old-llm.example.com/v1"
    FB_URL = "https://fb-llm.example.com/v1"

    def _agent_with_custom_providers(self, caller_extra_body=None):
        agent = _make_agent(
            fallback_model={
                "provider": "custom:fbprov",
                "model": "fb-model",
                "base_url": self.FB_URL,
            },
        )
        agent.provider = "custom"
        agent.model = "old-model"
        agent.base_url = self.OLD_URL
        agent._custom_providers = [
            {
                "name": "oldprov",
                "base_url": self.OLD_URL,
                "extra_body": {"enable_thinking": True, "old_only": 1},
            },
            {
                "provider_key": "fbprov",
                "base_url": self.FB_URL,
                "extra_body": {"top_k": 20},
            },
        ]
        # Simulate the init-time merge: provider extra_body + caller keys
        # (caller wins on conflict — agent_init._merge_custom_provider_extra_body).
        merged = {"enable_thinking": True, "old_only": 1}
        merged.update(caller_extra_body or {})
        agent.request_overrides = {"extra_body": merged}
        return agent

    def _activate(self, agent):
        with patch(
            "agent.auxiliary_client.resolve_provider_client",
            return_value=(_mock_client(base_url=self.FB_URL), "fb-model"),
        ), patch(
            "agent.model_metadata.get_model_context_length",
            return_value=128_000,
        ):
            assert agent._try_activate_fallback() is True

    def test_stale_provider_keys_removed_and_new_provider_merged(self):
        agent = self._agent_with_custom_providers()
        self._activate(agent)
        eb = agent.request_overrides.get("extra_body") or {}
        # Old provider's contributed keys are gone.
        assert "enable_thinking" not in eb
        assert "old_only" not in eb
        # Fallback provider's own extra_body is applied.
        assert eb.get("top_k") == 20

    def test_caller_override_keys_survive_fallback(self):
        agent = self._agent_with_custom_providers(
            caller_extra_body={"reasoning": {"effort": "high"}, "enable_thinking": False},
        )
        self._activate(agent)
        eb = agent.request_overrides.get("extra_body") or {}
        # Pure caller key survives untouched.
        assert eb.get("reasoning") == {"effort": "high"}
        # Caller redefined a key the old provider also set (caller won at
        # init: False != True) — the caller's value must survive key-scoped
        # removal.
        assert eb.get("enable_thinking") is False
        # But the key the old provider alone contributed is dropped.
        assert "old_only" not in eb
        assert eb.get("top_k") == 20

    def test_non_extra_body_overrides_untouched(self):
        agent = self._agent_with_custom_providers()
        agent.request_overrides["temperature"] = 0.2
        self._activate(agent)
        assert agent.request_overrides.get("temperature") == 0.2


# ── MoA preset as a fallback entry (#112525, #112623) ─────────────────────


def _write_moa_home(tmp_path, monkeypatch):
    """Real config.yaml with a MoA preset under a temp HERMES_HOME (genuine preset resolution)."""
    import hermes_yaml as yaml

    home = tmp_path / ".hermes"
    home.mkdir(exist_ok=True)
    (home / "config.yaml").write_text(yaml.safe_dump({
        "moa": {"default_preset": "default", "presets": {"default": {
            "enabled": True,
            "reference_models": [{"provider": "xai", "model": "grok-4-fast"}],
            "aggregator": {"provider": "xai", "model": "grok-4.6"},
        }}},
    }))
    monkeypatch.setenv("HERMES_HOME", str(home))
    return home


def _assert_bound_to_moa_preset(agent, preset="default"):
    from agent.conversation_loop import _moa_client_consumes_prepared_request

    assert (agent.provider, agent.requested_provider, agent.model) == ("moa", "moa", preset)
    assert (agent.base_url, agent.api_mode) == ("moa://local", "chat_completions")
    assert agent._client_kwargs == {}
    assert _moa_client_consumes_prepared_request(agent.client)


class TestMoaPresetFallback:
    def test_runtime_fallback_to_moa_preset_binds_the_facade(self, tmp_path, monkeypatch):
        """#112525 / #112623: a ``{provider: moa, model: <preset>}`` fallback entry activates the
        preset (facade, ``moa://local``), never the aggregator's HTTP client wearing the virtual
        identity (preset name on the aggregator wire → 404; ``provider == "moa"`` guards misfire)."""
        _write_moa_home(tmp_path, monkeypatch)
        agent = _make_agent(fallback_model={"provider": "moa", "model": "default"})
        aggregator_client = _mock_client(base_url="https://api.x.ai/v1/", api_key="xai-key")
        with patch("agent.auxiliary_client.resolve_provider_client",
                   return_value=(aggregator_client, "grok-4.6")):
            assert agent._try_activate_fallback() is True
        _assert_bound_to_moa_preset(agent)
        assert agent.client is not aggregator_client
        assert agent._provider_fallback_route == ("default", "moa")

    def test_init_time_fallback_to_moa_preset_binds_the_facade(self, tmp_path, monkeypatch):
        """Primary without credentials at init walks the chain: a MoA entry lands on the preset
        with virtual pins, not on the aggregator slug with the aggregator's kwargs."""
        _write_moa_home(tmp_path, monkeypatch)
        aggregator_client = _mock_client(base_url="https://api.x.ai/v1/", api_key="xai-key")

        def _route(provider, model=None, **_kw):
            return (aggregator_client, "grok-4.6") if provider == "moa" else (None, None)

        with (
            patch("tools.schemas.get_tool_definitions", return_value=[]),
            patch("tools.schemas.check_toolset_requirements", return_value={}),
            patch("agent.auxiliary_client.resolve_provider_client", side_effect=_route),
        ):
            agent = AIAgent(model="anthropic/claude-sonnet-4.5", provider="openrouter",
                            quiet_mode=True, skip_context_files=True, skip_memory=True,
                            fallback_model={"provider": "moa", "model": "default"})
        _assert_bound_to_moa_preset(agent)
        assert agent._fallback_activated is True
