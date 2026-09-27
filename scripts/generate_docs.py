"""Build public reference files from source and explicit backlog data only.

Never reads runtime settings, credentials, production data, or the network.
"""

import ast
import asyncio
import hashlib
import json
import subprocess
import tempfile
from collections import Counter
from pathlib import Path

from memora import __version__
from memora.api import create_app
from memora.auth import IdentityRegistry
from memora.mcp_server import create_mcp
from memora.models import Config, User
from memora.service import MemoryService
from memora.storage import JsonStorage


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() or path.read_text(encoding="utf-8") != value:
        path.write_text(value, encoding="utf-8")


def fence(value):
    return "\n```json\n" + json.dumps(value, indent=2, ensure_ascii=False) + "\n```\n"


def backlog(root, output):
    items = json.loads((root / "docs/backlog.json").read_text(encoding="utf-8"))
    ids = {item["id"] for item in items}
    if len(ids) != len(items):
        raise ValueError("Backlog IDs must be unique")
    for item in items:
        if item["priority"] not in {"P0", "P1", "P2"} or item["status"] not in {
            "planned",
            "in_progress",
            "blocked",
            "done",
        }:
            raise ValueError("Invalid backlog priority/status")
        if not set(item["depends_on"]).issubset(ids):
            raise ValueError("Unknown backlog dependency")
    counts = Counter(item["priority"] for item in items if item["status"] != "done")
    lines = [
        "# Build tally\n",
        f"**{sum(counts.values())} open items** · {counts['P0']} P0 · {counts['P1']} P1 · {counts['P2']} P2\n",
        "P0 prepares the service for wider use. P1 improves reliability and integration. P2 expands the product. Effort ranges are rough engineering estimates, not delivery commitments.\n",
        "This is the proposed next backlog. The current console, Neon database integration, MCP transports, and documentation platform are already implemented.\n",
        "**Recommended order:** versioned migrations → database query optimization; scoped credentials → deployment → backup drills. Add human sign-in before inviting human collaborators.\n",
        "| ID | Priority | Work | Area | Status | Estimate |\n| --- | --- | --- | --- | --- | --- |",
    ]
    for item in items:
        lines.append(
            f"| {item['id']} | {item['priority']} | [{item['title']}](#{item['id'].lower()}) | {item['area']} | {item['status']} | {item['effort']} |"
        )
    for item in items:
        lines.extend(
            [
                f"\n## {item['id']}: {item['title']} {{#{item['id'].lower()}}}\n",
                f"**{item['priority']} · {item['status']} · {item['effort']}**\n",
                f"Done when: {item['acceptance']}\n",
                "Dependencies: " + (", ".join(item["depends_on"]) or "None") + ".\n",
            ]
        )
    write(output / "backlog.md", "\n".join(lines) + "\n")


def generate(root):
    root = Path(root).resolve()
    output = root / "docs/generated"
    output.mkdir(parents=True, exist_ok=True)
    source_files = sorted((root / "src/memora").rglob("*.py"))
    digest = hashlib.sha256()
    fingerprint_files = sorted(
        path
        for path in (root / "src/memora").rglob("*")
        if path.suffix in {".py", ".js", ".html", ".css"}
    )
    for path in fingerprint_files:
        digest.update(path.relative_to(root).as_posix().encode())
        digest.update(path.read_bytes())
    result = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"], cwd=root, capture_output=True, text=True
    )
    commit = result.stdout.strip() if result.returncode == 0 else "unavailable"
    header = (
        f"Generated from Memora **{__version__}** source; base commit `{commit}`, "
        f"source fingerprint `{digest.hexdigest()[:12]}`. Local edits are included. "
        "Regenerated on every documentation build.\n"
    )
    with tempfile.TemporaryDirectory(prefix="memora-docs-") as directory:
        identity = User(id="docs-example", token="documentation-only-placeholder", role="owner")
        service = MemoryService(JsonStorage(directory), IdentityRegistry(Config(users=[identity])))
        spec = create_app(service).openapi()
        tools = asyncio.run(create_mcp(service, identity).list_tools())
    write(output / "openapi.json", json.dumps(spec, indent=2) + "\n")
    tool_schemas = [tool.model_dump(mode="json", exclude_none=True) for tool in tools]
    write(output / "mcp-tools.json", json.dumps(tool_schemas, indent=2) + "\n")
    lines = [
        "# HTTP API\n",
        header,
        "[Download OpenAPI JSON](openapi.json)\n",
        "Memory and console routes require bearer authentication. `/`, `/api`, and `/health` are public. `/mcp` is the authenticated MCP transport and is documented separately.\n",
    ]
    for path, operations in spec["paths"].items():
        for method, operation in operations.items():
            lines.append(f"\n## {method.upper()} `{path}`\n")
            lines.append(operation.get("summary", "") + "\n")
            if operation.get("parameters"):
                lines.append(
                    "| Parameter | Location | Required | Schema |\n| --- | --- | --- | --- |"
                )
                for param in operation["parameters"]:
                    schema = json.dumps(param["schema"]).replace("|", "\\|")
                    lines.append(
                        f"| `{param['name']}` | {param['in']} | {param.get('required', False)} | `{schema}` |"
                    )
            if operation.get("requestBody"):
                lines.append("Request body:" + fence(operation["requestBody"]))
            lines.append("Response contract:" + fence(operation.get("responses", {})))
    lines.append(
        "\nThe current REST handlers do not declare full response models; empty response schemas do not imply empty responses. See the memory guide and runtime results.\n"
    )
    write(output / "http.md", "\n".join(lines))
    lines = [
        "# MCP tools\n",
        header,
        "[Download tool schemas](mcp-tools.json)\n",
        f"**{len(tools)} tools** available over stdio, HTTP MCP, and the console bridge. Identity comes from authentication, never a tool argument.\n",
    ]
    for tool in tools:
        lines += [
            f"\n## `{tool.name}`\n",
            tool.description or "",
            "\nInput schema:" + fence(tool.inputSchema),
        ]
        if tool.outputSchema:
            lines.append("Output schema:" + fence(tool.outputSchema))
    write(output / "mcp.md", "\n".join(lines))
    lines = [
        "# Data schemas\n",
        header,
        "Pydantic validation schemas from the HTTP adapter. These are request models, not a claim that every persisted field is client-editable.\n",
    ]
    for name, schema in spec.get("components", {}).get("schemas", {}).items():
        lines.extend([f"\n## `{name}`\n", fence(schema)])
    write(output / "schemas.md", "\n".join(lines))
    lines = [
        "# Code map\n",
        header,
        "Source paths are relative to the repository root. Line numbers match this build.\n",
    ]
    for path in source_files:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        lines.append(f"\n## `{path.relative_to(root).as_posix()}`\n")
        if ast.get_docstring(tree):
            lines.append(ast.get_docstring(tree))
        lines.append("\n| Symbol | Line | Kind |\n| --- | --- | --- |")
        for node in tree.body:
            if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                lines.append(
                    f"| `{node.name}` | {node.lineno} | {'class' if isinstance(node, ast.ClassDef) else 'function'} |"
                )
                if isinstance(node, ast.ClassDef):
                    for child in node.body:
                        if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                            lines.append(
                                f"| `{node.name}.{child.name}` | {child.lineno} | method |"
                            )
    lines.extend(
        [
            "\n## Browser workspace\n",
            "`src/memora/static/shared-app.js` manages browser-owned chat tabs, streamed replies, automatic team synchronization, and the shared graph from directed backend nodes and edges. `shared-app.css` defines the responsive workspace and readable graph viewport; `index.html` defines chat, join, invitation, and graph panels. The legacy API console modules remain available for authenticated integration tooling.\n",
            "\n| Frontend file | Responsibility |\n| --- | --- |\n",
            "| `src/memora/static/index.html` | Browser-owned chat tabs, joining, invitation link, and team graph panel |\n",
            "| `src/memora/static/shared-app.js` | Chat rendering, streamed replies, shared-note state, directed graph layout and node inspection |\n",
            "| `src/memora/static/shared-app.css` | Responsive chat layout, readable graph nodes, typed edges, and selection states |\n",
            "| `src/memora/shared_context.py` | Browser sessions, participant ownership, Ollama inference, local persistence, shared notes, and team graph data |\n",
            "| `src/memora/static/app.js`, `buildout.js`, `style.css` | Authenticated developer and integration console modules |\n",
            "| `src/memora/static/favicon.svg` | Local workspace icon |\n",
        ]
    )
    write(output / "code-map.md", "\n".join(lines))
    backlog(root, output)
    write(
        output / "build.json",
        json.dumps(
            {
                "version": __version__,
                "base_commit": commit,
                "source_sha256": digest.hexdigest(),
                "mcp_tools": len(tools),
                "http_operations": sum(len(v) for v in spec["paths"].values()),
            },
            indent=2,
        )
        + "\n",
    )


if __name__ == "__main__":
    generate(Path(__file__).resolve().parents[1])
