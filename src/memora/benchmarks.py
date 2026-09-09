import copy
import threading
import time
from importlib.resources import files

from .auth import MemoryError
from .evaluation import evaluate


class Benchmarks:
    def __init__(self, service):
        self.service = service
        self.lock = threading.Lock()

    def run(self, user, benchmark="baseline"):
        if benchmark not in ("baseline", "semantic"):
            raise MemoryError("Unknown benchmark")
        if not self.lock.acquire(blocking=False):
            raise MemoryError("An evaluation is already running", 409)
        try:
            start = time.perf_counter()
            fixture = (
                str(files("memora").joinpath("fixtures/semantic.json"))
                if benchmark == "semantic"
                else None
            )
            report = evaluate(
                fixture_path=fixture,
                search_mode="hybrid" if benchmark == "semantic" else "lexical",
                semantic_search=self.service.search,
            )
            report["duration_ms"] = round((time.perf_counter() - start) * 1000, 2)
            with self.service.storage.transaction() as state:
                self.service._audit(state, user, "evaluation")
                entry = state["access_log"][-1]
                entry.update(benchmark=benchmark, report=report)
                return {
                    "id": entry["id"],
                    "timestamp": entry["timestamp"],
                    "benchmark": benchmark,
                    "report": report,
                }
        finally:
            self.lock.release()

    def list(self, user):
        with self.service.storage.transaction() as state:
            entries = [
                entry
                for entry in state["access_log"]
                if entry["action"] == "evaluation" and entry["user_id"] == user.id
            ]
            return [
                {
                    key: copy.deepcopy(entry[key])
                    for key in ("id", "timestamp", "benchmark", "report")
                }
                for entry in reversed(entries[-50:])
            ]
