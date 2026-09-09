"""Prepare a loopback-only portable PostgreSQL on Windows without a system service."""

import json
import os
import secrets
import socket
import subprocess
import urllib.request
import zipfile
from pathlib import Path

import psycopg


def main():
    if os.name != "nt":
        raise SystemExit("Use an installed PostgreSQL or compose.yaml on this platform")
    root = Path(os.environ["LOCALAPPDATA"]) / "Memora" / "postgres"
    root.mkdir(parents=True, exist_ok=True)
    archive = root / "postgresql-17.zip"
    executable = root / "pgsql" / "bin"
    if not (executable / "initdb.exe").exists():
        if not archive.exists():
            urllib.request.urlretrieve(
                "https://sbp.enterprisedb.com/getfile.jsp?fileid=1260491", archive
            )
        with zipfile.ZipFile(archive) as bundle:
            for member in bundle.infolist():
                if member.filename.startswith(("pgsql/bin/", "pgsql/lib/", "pgsql/share/")):
                    if not (root / member.filename).resolve().is_relative_to(root.resolve()):
                        raise RuntimeError("Invalid archive member")
                    bundle.extract(member, root)
    cluster = root / "cluster"
    credentials = root / "connection.json"
    if not credentials.exists():
        if cluster.exists():
            raise RuntimeError("Existing cluster has no connection file; refusing to replace it")
        port = 55432
        with socket.socket() as probe:
            try:
                probe.bind(("127.0.0.1", port))
            except OSError:
                probe.bind(("127.0.0.1", 0))
                port = probe.getsockname()[1]
        credentials.write_text(json.dumps({"password": secrets.token_urlsafe(32), "port": port}))
    settings = json.loads(credentials.read_text())
    if not (cluster / "PG_VERSION").exists():
        password_file = root / ".init-password"
        try:
            password_file.write_text(settings["password"], encoding="utf-8")
            subprocess.run(
                [
                    str(executable / "initdb.exe"),
                    "-D",
                    str(cluster),
                    "-U",
                    "memora",
                    "-A",
                    "scram-sha-256",
                    "--pwfile",
                    str(password_file),
                    "-E",
                    "UTF8",
                    "--locale=C",
                ],
                check=True,
            )
        finally:
            password_file.unlink(missing_ok=True)
    status = subprocess.run(
        [str(executable / "pg_ctl.exe"), "-D", str(cluster), "status"], capture_output=True
    )
    if status.returncode:
        subprocess.run(
            [
                str(executable / "pg_ctl.exe"),
                "-D",
                str(cluster),
                "-l",
                str(root / "postgres.log"),
                "-o",
                f"-p {settings['port']} -h 127.0.0.1",
                "-w",
                "start",
            ],
            check=True,
        )
    admin_dsn = f"postgresql://memora:{settings['password']}@127.0.0.1:{settings['port']}/postgres"
    with psycopg.connect(admin_dsn, autocommit=True) as connection:
        if not connection.execute("SELECT 1 FROM pg_database WHERE datname='memora'").fetchone():
            connection.execute("CREATE DATABASE memora")
    settings["database_url"] = admin_dsn.rsplit("/", 1)[0] + "/memora"
    settings["admin_url"] = admin_dsn
    credentials.write_text(json.dumps(settings, indent=2))
    print(f"PostgreSQL is ready on 127.0.0.1:{settings['port']}. Connection details: {credentials}")


if __name__ == "__main__":
    main()
