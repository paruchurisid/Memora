import json
import os
from pathlib import Path

from .postgres import PostgresStorage
from .storage import JsonStorage


def create_storage(directory, database_url=None):
    dsn = database_url or os.getenv("MEMORA_DATABASE_URL")
    config = Path(directory) / "runtime.json"
    if not dsn and config.exists():
        dsn = json.loads(config.read_text(encoding="utf-8")).get("database_url")
    return PostgresStorage(dsn, directory) if dsn else JsonStorage(directory)
