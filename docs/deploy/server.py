"""Standalone, authenticated server for a prebuilt documentation artifact."""

import argparse
import base64
import binascii
import hmac
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

import bcrypt


def create_server(directory, password_file, host="127.0.0.1", port=8001):
    root = Path(directory).resolve()
    if not (root / "index.html").is_file():
        raise ValueError("Build the documentation before starting its server")
    username, password_hash = Path(password_file).read_text(encoding="utf-8").strip().split(":", 1)
    if not username or not password_hash.startswith(("$2a$", "$2b$", "$2y$")):
        raise ValueError("Expected one username:bcrypt-hash credential record")
    encoded_hash = password_hash.encode("ascii")
    # Validate the hash once so malformed configuration fails at startup.
    bcrypt.checkpw(b"startup-validation", encoded_hash)

    class Handler(SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(root), **kwargs)

        def end_headers(self):
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("X-Robots-Tag", "noindex, nofollow")
            super().end_headers()

        def authenticated(self):
            header = self.headers.get("Authorization", "")
            if not header.startswith("Basic ") or len(header) > 1024:
                return False
            try:
                supplied_user, password = (
                    base64.b64decode(header[6:], validate=True).decode("utf-8").split(":", 1)
                )
                return hmac.compare_digest(
                    supplied_user.encode(), username.encode()
                ) and bcrypt.checkpw(password.encode(), encoded_hash)
            except (ValueError, UnicodeError, binascii.Error):
                return False

        def send_head(self):
            path = urlsplit(self.path).path
            if path == "/healthz":
                self.send_response(200)
                self.send_header("Content-Length", "0")
                self.end_headers()
                return None
            if not self.authenticated():
                self.send_response(401)
                self.send_header(
                    "WWW-Authenticate", 'Basic realm="Memora documentation", charset="UTF-8"'
                )
                self.send_header("Content-Length", "0")
                self.end_headers()
                return None
            clean = unquote(path)
            if (
                "\\" in clean
                or "\x00" in clean
                or any(part.startswith(".") for part in clean.split("/") if part)
            ):
                self.send_error(404)
                return None
            target = (root / clean.lstrip("/")).resolve()
            if not target.is_relative_to(root):
                self.send_error(404)
                return None
            return super().send_head()

        def list_directory(self, path):
            self.send_error(404)
            return None

        def log_message(self, format, *args):
            # Do not log credentials, query strings, or raw request headers.
            pass

    return ThreadingHTTPServer((host, port), Handler)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", default="site")
    parser.add_argument("--password-file", required=True)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8001)
    args = parser.parse_args()
    server = create_server(args.directory, args.password_file, args.host, args.port)
    print(f"Memora documentation listening on {args.host}:{args.port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
