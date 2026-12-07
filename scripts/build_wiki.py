"""Build the searchable engineering wiki shipped with the Memora package."""

import hashlib
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]


def main():
    with tempfile.TemporaryDirectory() as directory:
        site = Path(directory)
        subprocess.run(
            [sys.executable, "-m", "mkdocs", "build", "--strict", "--site-dir", directory],
            cwd=ROOT,
            check=True,
        )

        # External scripts work with the workspace's same-origin script policy.
        def external_script(match):
            data = match[1].encode()
            name = hashlib.sha256(data).hexdigest()[:16] + ".js"
            (site / "assets" / name).write_bytes(data)
            return f'<script src="/wiki/assets/{name}"></script>'

        for page in site.rglob("*.html"):
            html = page.read_text(encoding="utf-8")
            page.write_text(
                re.sub(r"<script>(.*?)</script>", external_script, html, flags=re.S),
                encoding="utf-8",
            )
        with ZipFile(ROOT / "src/memora/codebase_wiki.zip", "w", ZIP_DEFLATED) as archive:
            for path in sorted(site.rglob("*")):
                if path.is_file() and path.suffix != ".map":
                    archive.write(path, path.relative_to(site).as_posix())


if __name__ == "__main__":
    main()
