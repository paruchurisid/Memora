"""Locked JSON transactions with a redo journal for multi-file crash recovery."""

import json
import os
from contextlib import contextmanager
from pathlib import Path
from tempfile import NamedTemporaryFile

from filelock import FileLock


class StorageError(RuntimeError):
    pass


class JsonStorage:
    files = ("events", "conflicts", "access_log", "graph")

    def __init__(self, directory: str | Path):
        self.directory = Path(directory).resolve()
        self.directory.mkdir(parents=True, exist_ok=True)
        self.lock = FileLock(str(self.directory / ".memora.lock"), timeout=30)
        self.journal = self.directory / ".transaction.json"

    def _atomic_write(self, path: Path, value):
        temporary = None
        try:
            with NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=self.directory,
                prefix=".memora-",
                suffix=".tmp",
                delete=False,
            ) as stream:
                temporary = Path(stream.name)
                json.dump(value, stream, ensure_ascii=False, allow_nan=False, indent=2)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, path)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)

    def _read(self, path: Path):
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (ValueError, OSError) as exc:
            raise StorageError(f"Cannot read {path.name}; restore a valid backup") from exc

    def _validate(self, state):
        required = {"events", "conflicts", "access_log"}
        if (
            not isinstance(state, dict)
            or not required.issubset(state)
            or set(state) - set(self.files)
        ):
            raise StorageError("Invalid transaction structure")
        state.setdefault(
            "graph", {"branches": {}, "commits": {}, "proposals": {}, "merge_conflicts": {}}
        )
        if not isinstance(state["events"], dict) or not isinstance(state["conflicts"], dict):
            raise StorageError("Invalid event/conflict store")
        if not isinstance(state["access_log"], list) or not isinstance(state["graph"], dict):
            raise StorageError("Invalid access log")

    @contextmanager
    def transaction(self):
        with self.lock:
            if self.journal.exists():
                recovered = self._read(self.journal)
                self._validate(recovered)
                for name in self.files:
                    self._atomic_write(self.directory / f"{name}.json", recovered[name])
                self.journal.unlink()
            state = {}
            existing = [(self.directory / f"{name}.json").exists() for name in self.files]
            if any(existing) and not all(existing):
                raise StorageError("Incomplete data files; restore a consistent backup")
            for name in self.files:
                path = self.directory / f"{name}.json"
                state[name] = (
                    self._read(path) if path.exists() else ([] if name == "access_log" else {})
                )
            self._validate(state)
            before = json.dumps(state, sort_keys=True)
            yield state
            if before != json.dumps(state, sort_keys=True):
                self._atomic_write(self.journal, state)
                for name in self.files:
                    self._atomic_write(self.directory / f"{name}.json", state[name])
                self.journal.unlink()
