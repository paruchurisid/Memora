"""Verify model transport completion independently of the shared ticket UI."""

import copy
import io
import json
import urllib.request

import pytest

from memora.shared_context import SharedContext


@pytest.fixture
def provider(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "test")
    monkeypatch.setenv("LLM_MODEL", "test-model")
    monkeypatch.setenv("LLM_API_KEY", "transport-test-only-key")
    return SharedContext()


def test_local_stream_uses_supplied_ticket_messages_without_workspace_memory(provider, monkeypatch):
    provider.provider = "ollama"
    provider.base_url = "http://127.0.0.1:11434/v1"
    provider.state["memory"]["private"] = [{"prompt": "private secret", "response": "secret"}]
    before = copy.deepcopy(provider.state)
    messages = [{"role": "user", "content": "Inspect this ticket"}]
    captured = []

    def response(request, timeout):
        captured.append((request, timeout))
        return io.BytesIO(
            b'{"message":{"content":"Check "},"done":false}\n'
            b'{"message":{"content":"the logs."},"done":true}\n'
        )

    monkeypatch.setattr(urllib.request, "urlopen", response)
    assert list(provider.completion_stream(messages, num_predict=512)) == ["Check ", "the logs."]
    request, timeout = captured[0]
    assert request.full_url == "http://127.0.0.1:11434/api/chat"
    payload = json.loads(request.data)
    assert payload["messages"] == messages
    assert payload["options"]["num_predict"] == 512
    assert payload["stream"] is True
    assert timeout == 120
    assert provider.state == before


@pytest.mark.parametrize(
    "body",
    [
        b'{"message":{"content":"partial"},"done":false}\n',
        b'{"error":"internal failure details"}\n',
        b"not json\n",
        b'{"message":{"content":42},"done":true}\n',
    ],
)
def test_broken_local_streams_fail_instead_of_completing_a_partial_reply(
    provider, monkeypatch, body
):
    provider.provider = "ollama"
    monkeypatch.setattr(urllib.request, "urlopen", lambda *args, **kwargs: io.BytesIO(body))
    with pytest.raises(RuntimeError, match="could not complete"):
        list(provider.completion_stream([{"role": "user", "content": "Ticket question"}]))
    assert provider.model_status == "unavailable"


def test_compatible_provider_limits_reply_and_has_no_chat_side_effects(provider, monkeypatch):
    before = copy.deepcopy(provider.state)
    captured = []

    def response(request, timeout):
        captured.append(json.loads(request.data))
        return io.BytesIO(b'{"choices":[{"message":{"content":"Inspect the pool."}}]}')

    monkeypatch.setattr(urllib.request, "urlopen", response)
    assert list(provider.completion_stream([{"role": "user", "content": "Investigate"}])) == [
        "Inspect the pool."
    ]
    assert captured[0]["max_tokens"] == 512
    assert provider.state == before


def test_unconfigured_model_cannot_produce_a_demo_reply(provider, monkeypatch):
    provider.model = ""
    monkeypatch.setattr(
        urllib.request, "urlopen", lambda *args, **kwargs: pytest.fail("Model call")
    )
    with pytest.raises(RuntimeError, match="No AI model"):
        list(provider.completion_stream([{"role": "user", "content": "Ticket question"}]))


def test_structured_review_sends_native_schema_and_uses_deterministic_temperature(
    provider, monkeypatch
):
    provider.provider = "ollama"
    schema = {
        "type": "object",
        "properties": {"matches": {"type": "array"}},
        "required": ["matches"],
    }
    captured = []

    def response(request, timeout):
        captured.append(json.loads(request.data))
        return io.BytesIO(b'{"message":{"content":"{\\"matches\\":[]}"},"done":true}\n')

    monkeypatch.setattr(urllib.request, "urlopen", response)
    result = list(
        provider.completion_stream(
            [{"role": "user", "content": "Compare ticket evidence"}],
            num_predict=1024,
            response_format=schema,
        )
    )
    assert json.loads("".join(result)) == {"matches": []}
    assert captured[0]["format"] == schema
    assert captured[0]["options"]["temperature"] == 0
    assert captured[0]["options"]["num_predict"] == 1024
