"""Package only validated static docs and the independent serving utilities."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from check_docs import check

from memora import __version__


def main():
    root = Path(__file__).resolve().parents[1]
    check(root / "site")
    target = root / "dist" / f"memora-docs-{__version__}.zip"
    target.parent.mkdir(exist_ok=True)
    with ZipFile(target, "w", compression=ZIP_DEFLATED) as bundle:
        for path in sorted((root / "site").rglob("*")):
            if path.is_file():
                bundle.write(path, path.relative_to(root).as_posix())
        for source, destination in (
            ("docs/deploy/server.py", "server.py"),
            ("scripts/docs_password.py", "create_password.py"),
            ("docs/deploy/requirements.txt", "requirements.txt"),
            ("docs/deploy/RUNNING.md", "RUNNING.md"),
        ):
            bundle.write(root / source, destination)
    print(f"Created {target}")


if __name__ == "__main__":
    main()
