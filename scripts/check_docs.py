"""Check the generated artifact's local links and common credential leaks."""

import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if "id" in values:
            self.ids.add(values["id"])
        for key in ("href", "src"):
            if values.get(key):
                self.links.append(values[key])


def check(root):
    root = Path(root).resolve()
    pages = {}
    errors = []
    for path in root.rglob("*.html"):
        parser = Links()
        parser.feed(path.read_text(encoding="utf-8"))
        pages[path] = parser
    if root / "index.html" not in pages:
        raise ValueError("Missing documentation home")
    for path, parser in pages.items():
        for href in parser.links:
            url = urlsplit(href)
            if url.scheme or url.netloc:
                continue
            target = (
                (root / unquote(url.path).lstrip("/"))
                if url.path.startswith("/")
                else (path.parent / unquote(url.path))
                if url.path
                else path
            )
            target = target.resolve()
            if target.is_dir():
                target /= "index.html"
            if not target.is_relative_to(root) or not target.exists():
                errors.append(f"{path.relative_to(root)}: missing local target {href}")
            elif (
                url.fragment and target in pages and unquote(url.fragment) not in pages[target].ids
            ):
                errors.append(f"{path.relative_to(root)}: missing anchor {href}")
    sensitive = re.compile(r"npg_[A-Za-z0-9]{8,}|postgres(?:ql)?://[^\s<>\"']+:[^\s<>\"']+@")
    for path in root.rglob("*"):
        if (
            path.is_file()
            and path.suffix in {".html", ".json", ".js", ".css"}
            and sensitive.search(path.read_text(encoding="utf-8"))
        ):
            errors.append(f"Potential credential in {path.relative_to(root)}")
    search = json.loads((root / "search/search_index.json").read_text(encoding="utf-8"))
    if not search.get("docs"):
        errors.append("Search index is empty")
    if errors:
        raise ValueError("\n".join(errors[:30]))
    print(f"Validated {len(pages)} HTML pages, local links, search index, and credential patterns.")


if __name__ == "__main__":
    check(Path(__file__).resolve().parents[1] / "site")
