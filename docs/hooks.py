"""Regenerate reference content on every build and development reload."""

import json
import subprocess
import sys
from collections import Counter
from pathlib import Path


def on_pre_build(config, **kwargs):
    root = Path(config.config_file_path).parent
    # Fresh imports matter during mkdocs serve: a long-lived interpreter could
    # otherwise retain yesterday's route/tool definitions after a source edit.
    subprocess.run([sys.executable, str(root / "scripts/generate_docs.py")], cwd=root, check=True)


def on_page_markdown(markdown, page, config, **kwargs):
    if page.file.src_uri != "index.md":
        return markdown
    root = Path(config.config_file_path).parent
    build = json.loads((root / "docs/generated/build.json").read_text(encoding="utf-8"))
    backlog = json.loads((root / "docs/backlog.json").read_text(encoding="utf-8"))
    counts = Counter(item["priority"] for item in backlog if item["status"] != "done")
    values = {
        "open_items": sum(counts.values()),
        "p0": counts["P0"],
        "p1": counts["P1"],
        "p2": counts["P2"],
        "mcp_tools": build["mcp_tools"],
        "version": build["version"],
    }
    for name, value in values.items():
        markdown = markdown.replace("{{ " + name + " }}", str(value))
    return markdown
