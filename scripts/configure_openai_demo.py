"""Create two scoped OpenAI demo service-account keys and cap project spend.

This script never accepts keys as command-line arguments and never prints key
values. It requires an organization admin key in OPENAI_ADMIN_KEY and a
project ID in OPENAI_PROJECT_ID. The returned key values are written only to
the ignored data/openai-demo-keys.json file.
"""

import json
import os
import sys
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

BASE = "https://api.openai.com/v1"


def request(method, path, admin_key, body=None):
    payload = None if body is None else json.dumps(body).encode()
    response = Request(
        BASE + path,
        data=payload,
        method=method,
        headers={
            "Authorization": f"Bearer {admin_key}",
            "Content-Type": "application/json",
        },
    )
    try:
        with urlopen(response, timeout=30) as result:  # noqa: S310 - fixed official API origin
            return json.load(result)
    except HTTPError as exc:
        detail = exc.read().decode(errors="replace")
        raise RuntimeError(f"OpenAI admin request failed ({exc.code}): {detail[:500]}") from exc


def main():
    admin_key = os.getenv("OPENAI_ADMIN_KEY")
    project_id = os.getenv("OPENAI_PROJECT_ID")
    if not admin_key or not project_id:
        raise SystemExit("Set OPENAI_ADMIN_KEY and OPENAI_PROJECT_ID first; no keys were created.")

    output = Path("data/openai-demo-keys.json")
    output.parent.mkdir(parents=True, exist_ok=True)
    accounts = []
    for name in ("memora-alice", "memora-bob"):
        service_account = request(
            "POST",
            f"/organization/projects/{project_id}/service_accounts",
            admin_key,
            {"name": name, "create_service_account_only": True},
        )
        key = request(
            "POST",
            f"/organization/projects/{project_id}/service_accounts/{service_account['id']}/api_keys",
            admin_key,
            {"name": name, "expires_in_seconds": 30 * 24 * 60 * 60},
        )
        accounts.append(
            {"name": name, "service_account_id": service_account["id"], "api_key": key["value"]}
        )

    request(
        "POST",
        f"/organization/projects/{project_id}/spend_limit",
        admin_key,
        {"currency": "usd", "interval": "monthly", "threshold_amount": 10},
    )
    output.write_text(json.dumps({"project_id": project_id, "accounts": accounts}, indent=2) + "\n")
    print(
        f"Created two 30-day demo keys and set the project hard spend limit to $10/month: {output.resolve()}"
    )
    print("Key values were written only to the ignored local file and were not printed.")


if __name__ == "__main__":
    try:
        main()
    except (KeyError, RuntimeError) as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(1) from exc
