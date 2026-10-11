import hashlib
import hmac
import json
import time
import urllib.error
from contextlib import closing

import pytest
from fastapi.testclient import TestClient

from memora.api import create_app
from memora.imessage import IMessageBridge, verify_signature


def signature(body, timestamp=None):
    stamp = str(int(time.time()) if timestamp is None else timestamp)
    digest = hmac.new(b"secret", stamp.encode() + b"." + body, hashlib.sha256).hexdigest()
    return f"t={stamp},v1={digest}"


def event(number="1", sender="+15551234567", chat="chat_1"):
    return {
        "id": f"evt_{number}",
        "type": "message.received",
        "data": {
            "message_id": f"msg_{number}",
            "chat_id": chat,
            "sender": sender,
            "direction": "inbound",
            "protocol": "imessage",
            "group": None,
            "text": "Remember my favorite color is blue",
        },
    }


@pytest.fixture
def bridge(tmp_path, monkeypatch):
    monkeypatch.setenv("BLOOIO_API_KEY", "test-key")
    monkeypatch.setenv("BLOOIO_WEBHOOK_SECRET", "secret")
    monkeypatch.setenv("IMESSAGE_ALLOWED_SENDERS", "+15551234567,+15557654321")
    monkeypatch.setenv("LLM_MODEL", "")
    return IMessageBridge(tmp_path)


def rows(bridge):
    with closing(bridge.connect()) as db:
        return db.execute("SELECT * FROM messages ORDER BY seq").fetchall()


def test_signature_authenticates_raw_body_and_rejects_replays():
    body = b'{"test":1}'
    assert verify_signature(body, signature(body), "secret")
    assert not verify_signature(body + b" ", signature(body), "secret")
    assert not verify_signature(body, signature(body, int(time.time()) - 301), "secret")
    assert not verify_signature(body, signature(body, int(time.time()) + 301), "secret")
    for invalid in ["", "v1=nope", "t=nope,v1=nope", "t=1,v1=💥"]:
        assert not verify_signature(body, invalid, "secret")


def test_webhook_checks_auth_size_and_persists_before_ack(bridge, service):
    app = create_app(service)
    client = TestClient(app)  # No lifespan: deliberately leave the queue unprocessed.
    body = json.dumps(event()).encode()
    assert client.post("/integrations/imessage/webhook", content=body).status_code == 401
    headers = {"x-blooio-signature": signature(body)}
    response = client.post("/integrations/imessage/webhook", content=body, headers=headers)
    assert response.status_code == 202
    assert response.json() == {"status": "queued"}
    assert rows(app.state.imessage)[0]["prompt"] == event()["data"]["text"]
    assert (
        client.post("/integrations/imessage/webhook", content=body, headers=headers).json()[
            "status"
        ]
        == "duplicate"
    )
    assert client.post("/integrations/imessage/webhook", content=b"x" * 65537).status_code == 413
    for bad in [b"[]", b"{", b'{"type":"message.received","data":null}']:
        assert (
            client.post(
                "/integrations/imessage/webhook",
                content=bad,
                headers={"x-blooio-signature": signature(bad)},
            ).status_code
            == 422
        )


def test_filters_and_message_id_deduplication(bridge):
    for changes in [
        {"sender": "+15550000000"},
        {"direction": "outbound"},
        {"protocol": "sms"},
        {"group": {"group_id": "group"}},
        {"text": " "},
    ]:
        payload = event()
        payload["data"].update(changes)
        assert bridge.accept(payload) == "ignored"
    assert bridge.accept({"type": "message.delivered"}) == "ignored"
    assert bridge.accept(event()) == "queued"
    other_event = event()
    other_event["id"] = "evt_replay"
    assert bridge.accept(other_event) == "duplicate"
    assert len(rows(bridge)) == 1


def test_retry_reuses_reply_and_survives_restart(bridge, monkeypatch):
    generated, sent = [], []
    monkeypatch.setattr(bridge, "generate", lambda row: generated.append(row["prompt"]) or "Hi")

    def unavailable(row, reply):
        sent.append(reply)
        raise OSError("connection lost")

    monkeypatch.setattr(bridge, "send", unavailable)
    bridge.accept(event())
    bridge.process_one()
    assert rows(bridge)[0]["reply"] == "Hi"
    assert rows(bridge)[0]["status"] == "pending"
    restarted = IMessageBridge(bridge.path.parent)
    monkeypatch.setattr(restarted, "generate", lambda row: pytest.fail("regenerated reply"))
    monkeypatch.setattr(restarted, "send", lambda row, reply: sent.append(reply))
    with closing(bridge.connect()) as db, db:
        db.execute("UPDATE messages SET next_attempt=0")
    restarted.process_one()
    assert generated == [event()["data"]["text"]]
    assert sent == ["Hi", "Hi"]
    assert rows(bridge)[0]["status"] == "accepted"
    assert not restarted.process_one()


def test_provider_safety_limit_is_not_timer_retried(bridge, monkeypatch):
    bridge.accept(event())
    monkeypatch.setattr(bridge, "generate", lambda row: "Hi")

    def limited(row, reply):
        raise urllib.error.HTTPError("https://example.test", 429, "limited", {}, None)

    monkeypatch.setattr(bridge, "send", limited)
    bridge.process_one()
    assert rows(bridge)[0]["status"] == "failed"


def test_history_is_private_and_ordered(bridge, monkeypatch):
    from memora.shared_context import SharedContext

    context = SharedContext()
    context.model = "test"
    context.provider = "test"
    context.api_key = "test"
    prompts = []
    monkeypatch.setattr(context, "_llm", lambda messages, model: prompts.append(messages) or "Blue")
    bridge.context = context
    monkeypatch.setattr(bridge, "send", lambda row, reply: None)
    bridge.accept(event())
    bridge.process_one()
    bridge.accept(event("2"))
    bridge.process_one()
    assert prompts[1][1]["content"] == event()["data"]["text"]
    bridge.accept(event("3", sender="+15557654321", chat="chat_2"))
    bridge.process_one()
    assert len(prompts[2]) == 2  # Only system and this sender's new prompt.
    assert context.state["shared"] == []


def test_send_uses_chat_and_stable_idempotency_key(bridge, monkeypatch):
    requests = []

    class Response:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def read(self):
            return b"{}"

    def capture(request, timeout):
        requests.append(request)
        return Response()

    monkeypatch.setattr("urllib.request.urlopen", capture)
    bridge.accept(event())
    row = rows(bridge)[0]
    bridge.send(row, "Hi")
    bridge.send(row, "Hi")
    assert requests[0].full_url == "https://api.blooio.com/v4/chats/chat_1/messages"
    assert requests[0].headers["Idempotency-key"] == requests[1].headers["Idempotency-key"]
    assert json.loads(requests[0].data) == {"text": "Hi"}


def test_unconfigured_bridge_is_disabled(service, monkeypatch):
    for name in ["BLOOIO_API_KEY", "BLOOIO_WEBHOOK_SECRET", "IMESSAGE_ALLOWED_SENDERS"]:
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("LLM_MODEL", "")
    app = create_app(service)
    assert not app.state.imessage.enabled
    assert TestClient(app).post("/integrations/imessage/webhook", json=event()).status_code == 503


def test_pending_chat_preserves_order_without_blocking_other_senders(bridge, monkeypatch):
    bridge.accept(event())
    bridge.accept(event("2"))
    bridge.accept(event("3", sender="+15557654321", chat="chat_2"))
    with closing(bridge.connect()) as db, db:
        db.execute("UPDATE messages SET next_attempt=? WHERE seq=1", (time.time() + 100,))
    processed = []
    monkeypatch.setattr(bridge, "generate", lambda row: processed.append(row["seq"]) or "Hi")
    monkeypatch.setattr(bridge, "send", lambda row, reply: None)
    assert bridge.process_one()
    assert processed == [3]
    assert not bridge.process_one()


def test_expired_message_is_never_sent(bridge, monkeypatch):
    bridge.accept(event())
    with closing(bridge.connect()) as db, db:
        db.execute("UPDATE messages SET created=?", (time.time() - 24 * 3600,))
    monkeypatch.setattr(bridge, "generate", lambda row: pytest.fail("expired message generated"))
    monkeypatch.setattr(bridge, "send", lambda row, reply: pytest.fail("expired message sent"))
    bridge.process_one()
    assert rows(bridge)[0]["status"] == "failed"
