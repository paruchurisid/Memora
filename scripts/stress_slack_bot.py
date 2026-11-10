"""Exercise the Slack note handler in disposable storage; never posts to Slack."""

import argparse
import json
import statistics
import tempfile
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from memora.slack_bot import SlackNotes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--notes", type=int, default=500)
    parser.add_argument("--queries", type=int, default=200)
    parser.add_argument("--workers", type=int, default=16)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if min(args.notes, args.queries, args.workers) < 1:
        parser.error("All counts must be positive")
    report = {"notes": args.notes, "queries": args.queries, "workers": args.workers}
    errors = []

    def body(text, index, *, team="T1"):
        return {
            "team_id": team,
            "event_id": f"{team}-{index}",
            "event": {
                "type": "app_mention",
                "channel": f"C{index % 8}",
                "user": f"U{index % 8}",
                "ts": f"{index + 1}.000001",
                "text": f"<@BOT> {text}\n*Sent using* <@CONNECTOR>",
            },
        }

    with tempfile.TemporaryDirectory(prefix="memora-slack-stress-") as directory:
        path = Path(directory) / "notes.sqlite3"
        store = SlackNotes(path)

        def phase(name, requests, check):
            latencies = []

            def execute(request):
                started = time.perf_counter()
                try:
                    result = store.handle(request, "BOT")
                    check(request, result)
                except Exception as exc:
                    errors.append(f"{name}: {type(exc).__name__}: {exc}")
                finally:
                    latencies.append((time.perf_counter() - started) * 1000)

            started = time.perf_counter()
            with ThreadPoolExecutor(max_workers=args.workers) as pool:
                list(pool.map(execute, requests))
            elapsed = time.perf_counter() - started
            ordered = sorted(latencies)
            report[name] = {
                "requests": len(ordered),
                "seconds": round(elapsed, 3),
                "requests_per_second": round(len(ordered) / elapsed, 1),
                "median_ms": round(statistics.median(ordered), 2),
                "p95_ms": round(ordered[int((len(ordered) - 1) * 0.95)], 2),
                "max_ms": round(max(ordered), 2),
            }

        shares = [
            body(f"share Stress fixture topic{i} beacon{i} code VALUE-{i}", i)
            for i in range(args.notes)
        ]
        seen = Counter()

        def check_share(request, result):
            if result:
                assert "Shared with this Slack workspace" in result["reply"]
                seen[request["event_id"]] += 1

        phase("concurrent_shares_and_retries", shares * 4, check_share)
        assert len(seen) == args.notes and set(seen.values()) == {1}
        with store.connect() as db:
            assert db.execute("SELECT count(*) FROM notes").fetchone()[0] == args.notes
        store = SlackNotes(path)

        def check_query(request, result):
            index = int(request["event_id"].split("-")[-1]) - args.notes
            target = index % args.notes
            assert isinstance(result["reply"], list), "Expected matching note"
            sections = result["reply"]
            assert len(sections) == 3, "Retrieved unrelated notes"
            assert f"code VALUE-{target}" in sections[1]["text"]["text"]
            assert f"<@U{target % 8}>" in sections[2]["elements"][0]["text"]

        queries = [
            body(f"What is topic{i % args.notes} beacon{i % args.notes}?", args.notes + i)
            for i in range(args.queries)
        ]
        phase("queries_after_restart", queries, check_query)

        def check_miss(request, result):
            assert "No explicitly shared notes match" in result["reply"], "Unrelated note returned"

        misses = [
            body("quasar-wombat-zephyr-9981", args.notes + args.queries + i) for i in range(50)
        ]
        phase("unrelated_queries", misses, check_miss)
        cross_team = [body("topic0 beacon0", i, team="T2") for i in range(50)]
        phase("workspace_isolation", cross_team, check_miss)
        expected = args.notes + args.queries + 100
        assert len(store.pending("T1")) + len(store.pending("T2")) == expected
        for team in ("T1", "T2"):
            for event_id, _ in store.pending(team):
                store.delivered(team, event_id)
            assert not SlackNotes(path).pending(team)
        with store.connect() as db:
            report["integrity"] = db.execute("PRAGMA integrity_check").fetchone()[0]
        report["unique_events"] = expected
        report["errors"] = errors[:20]
        report["error_count"] = len(errors)
        report["passed"] = not errors and report["integrity"] == "ok"
    output = json.dumps(report, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(output + "\n")
    print(output)
    if not report["passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
