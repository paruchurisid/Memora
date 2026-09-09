"""Create a bcrypt credential file for the standalone internal documentation server."""

import argparse
import getpass
from pathlib import Path

import bcrypt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--user", default="memora")
    parser.add_argument("--output", type=Path, default=Path("data/docs.htpasswd"))
    args = parser.parse_args()
    if not args.user or any(character in args.user for character in ":\r\n"):
        parser.error("Username must not contain colons or newlines")
    password = getpass.getpass("Documentation password (12+ characters): ")
    if len(password) < 12 or len(password.encode()) > 72:
        parser.error("Use at least 12 characters and at most 72 UTF-8 bytes")
    if password != getpass.getpass("Confirm password: "):
        parser.error("Passwords do not match")
    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as stream:
        stream.write(f"{args.user}:{hashed}\n")
    print(f"Created credential file: {args.output}. Keep it outside the documentation artifact.")


if __name__ == "__main__":
    main()
