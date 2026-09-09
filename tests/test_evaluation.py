from memora.evaluation import evaluate, score


def test_fixture_meets_acceptance_criteria():
    report = evaluate()
    assert report["passed"]
    assert report["recall_accuracy"] == 1
    assert report["retrieval_precision"] == 1
    assert report["privacy_leakage_pct"] == 0
    assert report["conflict_rate"] == 0.25
    assert report["avg_event_freshness_hours"] > 0
    assert report["privacy_negative_control"]["detected_unauthorized_events"] == 1


def test_detector_reports_injected_private_event_and_missing_relevant():
    report = score(
        [{"id": "query", "user_id": "a", "relevant": ["public", "missing"]}],
        {"query": ["public", "b_private"]},
        {"a": ["public", "missing"]},
    )
    assert report["recall_accuracy"] == 0.5
    assert report["privacy_leakage_pct"] == 50
    assert report["cases"][0]["unauthorized"] == ["b_private"]
    assert report["cases"][0]["missing"] == ["missing"]


def test_no_observations_are_not_reported_as_perfect():
    report = score([{"id": "empty", "user_id": "a", "relevant": []}], {"empty": []}, {"a": []})
    assert report["recall_accuracy"] is None
    assert report["privacy_leakage_pct"] is None
