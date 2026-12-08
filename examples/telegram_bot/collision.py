"""Collision alerts: notice when two workspace members are working on related things.

Every check, this reads each member's recent shared chat messages (what they typed
with Share notes on; private messages are never read) from the Memora server's
workspace file, compares every pair of people
with the local embedding model, and sends a heads-up for pairs that look alike. A pair
is announced once, then again only after a cooldown.

This reads the server's own data file directly, so it works when the bot runs on the
same machine as `memora serve`. It covers people chatting in the workspace; chats with
the Telegram bot itself are stored elsewhere and are not compared.

What it can and can't tell: on hand-written test pairs it flagged 23 of 24 people doing
the same task and 0 of 24 doing unrelated things, but also about half of the pairs
working in the same area on different tasks. The embedder sees topic, not task, so the
alert says "related things", not "duplicate work".
"""

from __future__ import annotations

import json
import logging
import os
import time
from pathlib import Path

import cc_embed

log = logging.getLogger("collision")

_default_state = Path(__file__).resolve().parents[2] / "data" / "collision_state.json"
STATE_PATH = Path(os.environ.get("COLLISION_STATE", _default_state))


def _setting(name: str, default: str) -> str:
    return os.environ.get(name, default).strip() or default


def enabled() -> bool:
    return _setting("COLLISION_ALERTS", "1").lower() not in ("0", "false", "no", "off")


def source_path(repo_root: Path) -> Path:
    """The server's workspace file: COLLISION_SOURCE, else <MEMORA_DATA_DIR>/shared_context.json."""
    explicit = os.environ.get("COLLISION_SOURCE", "").strip()
    if explicit:
        return Path(explicit)
    data_dir = Path(_setting("MEMORA_DATA_DIR", "data"))
    if not data_dir.is_absolute():
        data_dir = repo_root / data_dir
    return data_dir / "shared_context.json"


def recent_messages(path: Path, now: float | None = None) -> dict[str, list[str]]:
    """{display name: [their latest shared messages]} for people active inside the window.
    Participant ids that share a name (the same person reconnecting) are merged, so
    nobody collides with themselves."""
    now = time.time() if now is None else now
    window = float(_setting("COLLISION_WINDOW_MINUTES", "30")) * 60
    keep = int(_setting("COLLISION_MAX_MESSAGES", "5"))
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    participants = state.get("participants") or {}
    people: dict[str, dict] = {}
    for pid, turns in (state.get("memory") or {}).items():
        name = str((participants.get(pid) or {}).get("name") or pid).strip()
        for turn in turns or []:
            if turn.get("visibility") != "shared":
                continue  # respect the Share notes toggle: private messages stay private
            text = " ".join(str(turn.get("prompt") or "").split())
            ts = float(turn.get("ts") or 0)
            if len(text) < 8 or text.startswith("/") or now - ts > window:
                continue
            person = people.setdefault(name.casefold(), {"name": name, "msgs": []})
            person["msgs"].append((ts, text))
    return {
        p["name"]: [t for _, t in sorted(p["msgs"])[-keep:]] for p in people.values() if p["msgs"]
    }


def find_collisions(people: dict[str, list[str]], min_sim: float | None = None):
    """[(name_a, name_b, sim, msg_a, msg_b)] for pairs at or above the threshold."""
    if min_sim is None:
        min_sim = float(_setting("COLLISION_MIN_SIM", "0.63"))
    names = sorted(people, key=str.casefold)
    hits = []
    for i, a in enumerate(names):
        for b in names[i + 1 :]:
            result = cc_embed.pair_similarity(people[a], people[b])
            if result is None:
                continue
            sim, msg_a, msg_b = result
            hit = sim >= min_sim
            log.info(
                "collision: %s vs %s  sim=%.3f %s min %.2f  -> %s",
                a,
                b,
                sim,
                ">=" if hit else "<",
                min_sim,
                "ALERT" if hit else "no alert",
            )
            if hit:
                hits.append((a, b, sim, msg_a, msg_b))
    return hits


def _load_state() -> dict:
    try:
        return json.loads(STATE_PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"alerted": {}}


def _save_state(state: dict) -> None:
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    tmp = STATE_PATH.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, indent=2), encoding="utf-8")
    tmp.replace(STATE_PATH)


def format_alert(a: str, b: str, msg_a: str, msg_b: str) -> str:
    return (
        f"👥 {a} and {b} both seem to be working on related things right now. "
        "Might be worth syncing.\n\n"
        f'{a}: "{msg_a[:200]}"\n'
        f'{b}: "{msg_b[:200]}"'
    )


def check(repo_root: Path, send, recipients, now: float | None = None) -> int:
    """Run one collision check and send new alerts. Returns how many were sent."""
    if not enabled() or not recipients:
        return 0
    now = time.time() if now is None else now
    people = recent_messages(source_path(repo_root), now)
    if len(people) < 2:
        return 0
    cooldown = float(_setting("COLLISION_COOLDOWN_MINUTES", "120")) * 60
    state = _load_state()
    alerted = state.setdefault("alerted", {})
    sent = 0
    for a, b, _sim, msg_a, msg_b in find_collisions(people):
        key = "|".join(sorted((a.casefold(), b.casefold())))
        if now - float(alerted.get(key, 0)) < cooldown:
            continue
        text = format_alert(a, b, msg_a, msg_b)
        for chat_id in recipients:
            try:
                send(chat_id, text)
            except Exception as exc:
                log.warning("Could not send collision alert to %s: %s", chat_id, exc)
        alerted[key] = now
        sent += 1
    if sent:
        _save_state(state)
    return sent
