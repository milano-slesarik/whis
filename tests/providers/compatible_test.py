from unittest.mock import Mock

import pytest

from whis import config, providers


def test_compatible_local_server(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "other")
    monkeypatch.setenv("OPENAI_BASE_URL", "https://unused.invalid")
    monkeypatch.delenv("WHIS_COMPATIBLE_API_KEY", raising=False)
    monkeypatch.setattr(config, "config_toml", {"base_url": "http://localhost:1234/v1"})
    sdk = Mock()
    monkeypatch.setattr(providers, "OpenAI", sdk)
    client = providers.registry.create("compatible", "team/local")
    sdk.assert_called_once_with(base_url="http://localhost:1234/v1", api_key="local")
    create = sdk.return_value.chat.completions.create
    create.return_value.choices = [Mock()]
    create.return_value.choices[0].message.content = "example"
    assert client.say("Test") == "example"
    assert create.call_args.kwargs["model"] == "team/local"


def test_compatible_explicit_key_and_override(monkeypatch):
    monkeypatch.setenv("WHIS_BASE_URL", "https://example.org/api/v1")
    monkeypatch.setenv("WHIS_COMPATIBLE_API_KEY", "own")
    sdk = Mock()
    monkeypatch.setattr(providers, "OpenAI", sdk)
    providers.registry.create("compatible", "team/model")
    sdk.assert_called_once_with(base_url="https://example.org/api/v1", api_key="own")
    providers.registry.create("openai", "standard")
    sdk.assert_called_with()


def test_compatible_requires_a_server(monkeypatch):
    monkeypatch.setattr(config, "config_toml", {})
    monkeypatch.delenv("WHIS_BASE_URL", raising=False)
    with pytest.raises(ValueError, match="WHIS_BASE_URL"):
        providers.registry.create("compatible", "team/local")
