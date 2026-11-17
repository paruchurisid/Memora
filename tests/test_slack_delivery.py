import threading

from memora.slack_answers import LocalAnswerer
from memora.slack_bot import SlackNotes
from memora.slack_delivery import Publisher


def test_slow_channel_does_not_block_other_channels(tmp_path):
    notes = SlackNotes(tmp_path / "notes.sqlite3")
    for channel in ("SLOW", "FAST"):
        notes.handle(
            {
                "team_id": "T1",
                "event_id": channel,
                "event": {
                    "type": "app_mention",
                    "channel": channel,
                    "ts": "1.0",
                    "user": "U1",
                    "text": "status",
                },
            },
            "BOT",
        )
    started, release, fast_delivered = threading.Event(), threading.Event(), threading.Event()

    class Web:
        def chat_postMessage(self, **result):
            if result["channel"] == "SLOW":
                started.set()
                assert release.wait(3)
            else:
                fast_delivered.set()

    publisher = Publisher(notes, "T1", Web(), threading.Event())
    try:
        publisher.flush()
        assert started.wait(2)
        assert fast_delivered.wait(2), "Other channel waited for slow delivery"
    finally:
        release.set()
        publisher.close()
    assert notes.pending("T1") == []


def test_answers_are_cached_but_reference_changes_invalidate_cache(monkeypatch):
    answerer = LocalAnswerer()
    calls = []

    def request(messages):
        calls.append(messages)
        return "The answer is 42."

    monkeypatch.setattr(answerer, "request", request)
    assert answerer.answer("17 plus 25?", []) == "The answer is 42."
    answerer.answer("17 plus 25?", [])
    assert len(calls) == 1
    references = ["Notes", {"type": "section", "text": {"text": "A new shared note"}}]
    answerer.answer("17 plus 25?", references)
    assert len(calls) == 2
