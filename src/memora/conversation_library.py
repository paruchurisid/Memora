"""Conversation archives: summaries and transcripts share one access boundary."""

import re
import time
import uuid

TOPICS = {
    "Debugging": ("bug", "error", "debug", "traceback", "fix", "crash"),
    "Architecture": ("architecture", "design", "service", "schema", "system"),
    "Testing": ("test", "pytest", "coverage", "assert", "evaluation"),
    "Deployment": ("deploy", "docker", "release", "ci/cd", "pipeline"),
    "Research": ("research", "compare", "investigate", "experiment"),
}


def text_field(body, key, maximum, default=""):
    value = body.get(key, default)
    if not isinstance(value, str) or len(value.strip()) > maximum:
        raise ValueError(f"{key} must be text of at most {maximum} characters")
    return value.strip()


def archive(body, owner, author, turns):
    title = text_field(body, "title", 120)
    project = text_field(body, "project", 80, "Unsorted") or "Unsorted"
    source = text_field(body, "source", 80, "Memora") or "Memora"
    tags = body.get("tags", [])
    if not isinstance(tags, list) or len(tags) > 12:
        raise ValueError("Provide at most 12 tags")
    if any(not isinstance(tag, str) or not 1 <= len(tag.strip()) <= 40 for tag in tags):
        raise ValueError("Tags must contain between 1 and 40 characters")
    if not turns:
        raise ValueError("Add a conversation before saving it")
    transcript = "\n".join(f"{turn['prompt']}\n{turn['response']}" for turn in turns)
    category = text_field(body, "category", 80)
    if not category:
        words = set(re.findall(r"[\w/]+", transcript.lower()))
        scores = {topic: len(words.intersection(keywords)) for topic, keywords in TOPICS.items()}
        category = max(scores, key=scores.get) if max(scores.values()) else "General"
    # Extractive fallback never invents decisions or erases the source transcript.
    excerpts = [" ".join(turn["prompt"].split())[:240] for turn in turns]
    summary = "\n".join(
        f"• {excerpt}"
        + (f"\n  Assistant: {' '.join(turn['response'].split())[:320]}" if turn["response"] else "")
        for excerpt, turn in zip(excerpts[:8], turns[:8], strict=True)
    )
    if len(turns) > 8:
        summary += f"\n… and {len(turns) - 8} more exchanges in the transcript."
    now = time.time()
    return {
        "id": uuid.uuid4().hex,
        "owner": owner,
        "author": author,
        "title": title or excerpts[0][:120] or "Untitled conversation",
        "project": project,
        "category": category,
        "tags": list(dict.fromkeys(tag.strip() for tag in tags)),
        "source": source,
        "summary": summary,
        "summary_method": "Extractive overview of conversation excerpts",
        "notes": [],
        "visibility": "private",
        "created_at": now,
        "updated_at": now,
        "turns": turns,
    }
