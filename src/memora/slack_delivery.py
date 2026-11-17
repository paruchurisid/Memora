"""Deliver independent Slack channels concurrently without blocking event receipt."""

import logging
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor

LOG = logging.getLogger(__name__)


class Publisher:
    def __init__(self, notes, team, web, wake):
        self.notes, self.team, self.web, self.wake = notes, team, web, wake
        self.pool = ThreadPoolExecutor(max_workers=4, thread_name_prefix="slack-send")
        self.lock = threading.Lock()
        self.inflight = set()
        self.retry_at = {}
        self.channels = {}

    def flush(self):
        for event_id, result in self.notes.pending(self.team):
            with self.lock:
                if event_id in self.inflight or self.retry_at.get(event_id, 0) > time.monotonic():
                    continue
                self.inflight.add(event_id)
                channel_lock = self.channels.setdefault(result["channel"], threading.Lock())
            self.pool.submit(self.send, event_id, result, channel_lock)

    def send(self, event_id, result, channel_lock):
        started = time.monotonic()
        try:
            with channel_lock:
                reply = result.pop("reply")
                result["client_msg_id"] = str(uuid.uuid5(uuid.NAMESPACE_URL, self.team + event_id))
                if isinstance(reply, list):
                    title, *sections = reply
                    blocks = [{"type": "section", "text": {"type": "mrkdwn", "text": title}}]
                    self.web.chat_postMessage(
                        **result,
                        text=title,
                        blocks=blocks + sections,
                        unfurl_links=False,
                        unfurl_media=False,
                    )
                else:
                    self.web.chat_postMessage(
                        **result, text=reply, unfurl_links=False, unfurl_media=False
                    )
                self.notes.delivered(self.team, event_id)
            LOG.info("Delivered event %s in %.0fms", event_id, (time.monotonic() - started) * 1000)
        except Exception as exc:
            with self.lock:
                self.retry_at[event_id] = time.monotonic() + 5
            LOG.error("Delivery queued for retry (%s)", type(exc).__name__)
        finally:
            with self.lock:
                self.inflight.discard(event_id)
            self.wake.set()

    def close(self):
        self.pool.shutdown(wait=True)
