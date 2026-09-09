import importlib.util
import json
import threading
from pathlib import Path

import httpx
import pytest

bcrypt = pytest.importorskip("bcrypt", reason="Install the docs extra to test standalone docs")
pytest.importorskip("mkdocs", reason="Install the docs extra to test documentation")
ROOT = Path(__file__).parents[1]


def load(relative):
    spec = importlib.util.spec_from_file_location(Path(relative).stem, ROOT / relative)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_generated_reference_ignores_live_configuration(tmp_path, monkeypatch):
    generator = load("scripts/generate_docs.py")
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs/backlog.json").write_bytes((ROOT / "docs/backlog.json").read_bytes())
    source = tmp_path / "src/memora"
    source.mkdir(parents=True)
    (source / "sample.py").write_text("def source_symbol():\n    pass\n")
    monkeypatch.setenv("MEMORA_DATABASE_URL", "must-not-be-used")
    monkeypatch.setenv("MEMORA_CONFIG", "missing-private-file")
    generator.generate(tmp_path)
    generated = tmp_path / "docs/generated"
    spec = json.loads((generated / "openapi.json").read_text())
    assert "/memory/lifecycle" in spec["paths"]
    assert "source_symbol" in (generated / "code-map.md").read_text()
    assert "20 open items" in (generated / "backlog.md").read_text()
    before = {p.name: p.read_bytes() for p in generated.iterdir()}
    generator.generate(tmp_path)
    assert {p.name: p.read_bytes() for p in generated.iterdir()} == before
    (source / "sample.py").write_text("def changed_symbol():\n    pass\n")
    generator.generate(tmp_path)
    assert (generated / "build.json").read_bytes() != before["build.json"]
    assert "changed_symbol" in (generated / "code-map.md").read_text()
    assert all(b"must-not-be-used" not in p.read_bytes() for p in generated.iterdir())


def test_internal_server_protects_pages_assets_and_traversal(tmp_path):
    module = load("docs/deploy/server.py")
    site = tmp_path / "site"
    site.mkdir()
    (site / "index.html").write_text("Internal handbook")
    (site / "search").mkdir()
    (site / "search/search_index.json").write_text('{"internal": true}')
    (tmp_path / "private.txt").write_text("Never served")
    password_file = tmp_path / "credentials"
    password_file.write_text(
        "reader:" + bcrypt.hashpw(b"test-password", bcrypt.gensalt(4)).decode()
    )
    server = module.create_server(site, password_file, port=0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_port}"
    try:
        with httpx.Client(base_url=base) as client:
            assert client.get("/healthz").status_code == 200
            for path in ("/", "/search/search_index.json"):
                assert client.get(path).status_code == 401
                assert client.get(path, auth=("reader", "wrong")).status_code == 401
                response = client.get(path, auth=("reader", "test-password"))
                assert response.status_code == 200
                assert response.headers["cache-control"] == "no-store"
            assert client.head("/").status_code == 401
            assert client.get("/search/", auth=("reader", "test-password")).status_code == 404
            assert (
                client.get("/%2e%2e/private.txt", auth=("reader", "test-password")).status_code
                == 404
            )
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


def test_artifact_check_rejects_broken_links_and_credentials(tmp_path):
    checker = load("scripts/check_docs.py")
    (tmp_path / "search").mkdir()
    (tmp_path / "search/search_index.json").write_text('{"docs": [{"title": "test"}]}')
    home = tmp_path / "index.html"
    home.write_text('<a href="missing/">Broken</a>')
    with pytest.raises(ValueError, match="missing local target"):
        checker.check(tmp_path)
    home.write_text("<p>npg_fakecredential0000</p>")
    with pytest.raises(ValueError, match="Potential credential"):
        checker.check(tmp_path)
    home.write_text('<h1 id="home">Handbook</h1><a href="#home">Home</a>')
    checker.check(tmp_path)
