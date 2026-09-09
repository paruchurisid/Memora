"""Evaluation uses independently labeled relevance and visibility, not the ACL engine."""

import json
import time
from datetime import datetime, timedelta
from importlib.resources import files
from pathlib import Path
from tempfile import TemporaryDirectory

from .auth import IdentityRegistry
from .models import AccessRules, Config, PerspectiveInput, StoreInput, utcnow
from .service import MemoryService
from .storage import JsonStorage


def score(cases: list[dict], predictions: dict[str, list[str]], allowed: dict[str, list[str]]):
    relevant_count = retrieved_count = hits = leaked = 0
    details = []
    for case in cases:
        returned = set(predictions.get(case["id"], []))
        relevant = set(case["relevant"])
        permitted = set(allowed.get(case["user_id"], []))
        found = len(returned & relevant)
        contamination = sorted(returned - permitted)
        relevant_count += len(relevant)
        retrieved_count += len(returned)
        hits += found
        leaked += len(contamination)
        details.append(
            {
                "case_id": case["id"],
                "recall": found / len(relevant) if relevant else None,
                "returned": sorted(returned),
                "missing": sorted(relevant - returned),
                "unauthorized": contamination,
            }
        )
    return {
        "recall_accuracy": hits / relevant_count if relevant_count else None,
        "retrieval_precision": hits / retrieved_count if retrieved_count else None,
        "privacy_leakage_pct": 100 * leaked / retrieved_count if retrieved_count else None,
        "relevant_observations": relevant_count,
        "retrieved_observations": retrieved_count,
        "unauthorized_observations": leaked,
        "cases": details,
    }


def evaluate(
    fixture_path: str | None = None,
    predictions_path: str | None = None,
    search_mode: str = "lexical",
    semantic_search=None,
):
    fixture = json.loads(
        Path(fixture_path).read_text(encoding="utf-8")
        if fixture_path
        else files("memora").joinpath("fixtures/demo.json").read_text(encoding="utf-8")
    )
    identities = IdentityRegistry(Config.model_validate({"users": fixture["users"]}))
    with TemporaryDirectory(prefix="memora-eval-") as directory:
        service = MemoryService(JsonStorage(directory), identities)
        if semantic_search is not None:
            service.search = semantic_search
        ids = {}
        for item in fixture["events"]:
            user = identities.users[item["author"]]
            request = StoreInput(
                content=item["content"],
                context_tag=item["context_tag"],
                tags=item.get("tags", []),
                access_rules=AccessRules.model_validate(item["access_rules"]),
                timestamp=utcnow() - timedelta(hours=item.get("age_hours", 1)),
            )
            event_id = service.store(user, request)["id"]
            ids[item["key"]] = event_id
            for perspective in item.get("perspectives", []):
                service.add_perspective(
                    identities.users[perspective["author"]],
                    event_id,
                    PerspectiveInput(
                        interpretation=perspective["interpretation"],
                        confidence=perspective.get("confidence", 1),
                    ),
                )
        keys = {value: key for key, value in ids.items()}
        predictions = {}
        ages = []
        latencies = []
        for case in fixture["queries"]:
            started = time.perf_counter()
            results = service.retrieve(
                identities.users[case["user_id"]],
                query=case.get("query", ""),
                tag=case.get("tag"),
                context_tag=case.get("context_tag"),
                limit=case.get("limit", 1000),
                mode=case.get("mode", search_mode),
            )
            latencies.append((time.perf_counter() - started) * 1000)
            predictions[case["id"]] = [keys[e["id"]] for e in results]
            ages.extend(
                (utcnow() - datetime.fromisoformat(e["timestamp"])).total_seconds() / 3600
                for e in results
            )
        if predictions_path:
            predictions = json.loads(Path(predictions_path).read_text(encoding="utf-8"))
            ages = []  # External predictions have no trusted access-time metadata.
        report = score(fixture["queries"], predictions, fixture["allowed"])
        conflicts = sum(len(e.get("perspectives", [])) > 1 for e in fixture["events"])
        report.update(
            total_events=len(ids),
            conflict_rate=conflicts / len(ids) if ids else 0.0,
            avg_event_freshness_hours=sum(ages) / len(ages) if ages else None,
            source="external_predictions" if predictions_path else "isolated_fixture_run",
            search_mode=search_mode,
            latency_avg_ms=round(sum(latencies) / len(latencies), 2) if latencies else None,
            latency_p95_ms=round(
                sorted(latencies)[min(len(latencies) - 1, int(len(latencies) * 0.95))], 2
            )
            if latencies
            else None,
        )
        # A separate negative control proves that the detector reports a real cross-user leak.
        negative = score(
            [{"id": "negative_control", "user_id": "probe", "relevant": ["public"]}],
            {"negative_control": ["public", "other_user_private"]},
            {"probe": ["public"]},
        )
        report["privacy_negative_control"] = {
            "injected_unauthorized_events": 1,
            "detected_unauthorized_events": negative["unauthorized_observations"],
            "privacy_leakage_pct": negative["privacy_leakage_pct"],
        }
        report["passed"] = (
            report["recall_accuracy"] is not None
            and report["recall_accuracy"] > 0.85
            and report["privacy_leakage_pct"] is not None
            and report["privacy_leakage_pct"] < 5
            and report["conflict_rate"] > 0
            and negative["unauthorized_observations"] == 1
        )
        return report
