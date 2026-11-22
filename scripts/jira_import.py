"""Create the project backlog in Jira Cloud from docs/planning/jira_backlog.csv.

Usage:
    python scripts/jira_import.py --dry-run   # show what would be created (no credentials needed)
    python scripts/jira_import.py             # create the issues in Jira

Credentials are read from `.env.jira` in the project root (never commit it):
    JIRA_BASE_URL=https://your-site.atlassian.net
    JIRA_EMAIL=you@example.com
    JIRA_API_TOKEN=<token from https://id.atlassian.com/manage-profile/security/api-tokens>
    JIRA_PROJECT_KEY=KAN

The script is idempotent: every created issue is recorded in
docs/planning/jira_issue_map.json, and recorded issues are skipped on the next run.
"""

from __future__ import annotations

import argparse
import base64
import csv
import json
import os
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "docs" / "planning" / "jira_backlog.csv"
MAP_PATH = ROOT / "docs" / "planning" / "jira_issue_map.json"
ENV_PATH = ROOT / ".env.jira"
REQUIRED_SETTINGS = ("JIRA_BASE_URL", "JIRA_EMAIL", "JIRA_API_TOKEN", "JIRA_PROJECT_KEY")


# --------------------------------------------------------------------------- #
# Domain: what a backlog item is
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class BacklogItem:
    csv_id: str
    parent_csv_id: str | None
    issue_type: str
    summary: str
    description: str
    priority: str
    labels: tuple[str, ...]


def load_backlog(path: Path) -> list[BacklogItem]:
    """Parse the CSV. Parents (Epics) are returned first so children can link to them."""
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
        col = {name: i for i, name in enumerate(header)}
        label_cols = [i for i, name in enumerate(header) if name == "Labels"]
        items = [
            BacklogItem(
                csv_id=row[col["Issue ID"]],
                parent_csv_id=row[col["Parent ID"]] or None,
                issue_type=row[col["Issue Type"]],
                summary=row[col["Summary"]],
                description=row[col["Description"]],
                priority=row[col["Priority"]],
                labels=tuple(row[i] for i in label_cols if row[i]),
            )
            for row in reader
            if row
        ]
    return sorted(items, key=lambda item: item.parent_csv_id is not None)  # stable sort


# --------------------------------------------------------------------------- #
# Configuration
# --------------------------------------------------------------------------- #
def load_settings(env_path: Path) -> dict[str, str]:
    """Read KEY=VALUE pairs from .env.jira; real environment variables take precedence."""
    settings: dict[str, str] = {}
    if env_path.exists():
        for line in env_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                settings[key.strip()] = value.strip().strip('"').strip("'")
    settings.update({k: os.environ[k] for k in REQUIRED_SETTINGS if k in os.environ})

    missing = [k for k in REQUIRED_SETTINGS if not settings.get(k)]
    if missing:
        sys.exit(f"Missing settings: {', '.join(missing)}. Fill them in {env_path.name}.")
    return settings


# --------------------------------------------------------------------------- #
# Infrastructure: a tiny Jira REST client
# --------------------------------------------------------------------------- #
class JiraError(Exception):
    def __init__(self, status: int, body: str) -> None:
        super().__init__(f"HTTP {status}: {body}")
        self.status = status
        self.body = body


class JiraClient:
    def __init__(self, base_url: str, email: str, api_token: str) -> None:
        self.base_url = base_url.rstrip("/")
        credentials = base64.b64encode(f"{email}:{api_token}".encode()).decode()
        self.headers = {
            "Authorization": f"Basic {credentials}",
            "Accept": "application/json",
            "Content-Type": "application/json",
        }

    def request(self, method: str, path: str, body: dict[str, Any] | None = None) -> Any:
        data = json.dumps(body).encode() if body is not None else None
        max_attempts = 5
        for attempt in range(max_attempts):
            req = urllib.request.Request(
                self.base_url + path, data=data, method=method, headers=self.headers
            )
            try:
                with urllib.request.urlopen(req, timeout=30) as resp:
                    raw = resp.read()
                    return json.loads(raw) if raw else None
            except urllib.error.HTTPError as exc:
                # 429 = rate limited: wait and retry, as the API asks us to.
                if exc.code == 429 and attempt < max_attempts - 1:
                    retry_after = exc.headers.get("Retry-After", "")
                    time.sleep(int(retry_after) if retry_after.isdigit() else 2**attempt)
                    continue
                raise JiraError(exc.code, exc.read().decode(errors="replace")) from None
        raise RuntimeError("unreachable")

    def myself(self) -> dict[str, Any]:
        return self.request("GET", "/rest/api/2/myself")

    def project(self, key: str) -> dict[str, Any]:
        return self.request("GET", f"/rest/api/2/project/{key}")

    def create_issue(self, fields: dict[str, Any]) -> str:
        # API v2 accepts the description as wiki-markup text ("* item" -> bullet list).
        return self.request("POST", "/rest/api/2/issue", {"fields": fields})["key"]


# --------------------------------------------------------------------------- #
# Application: import logic
# --------------------------------------------------------------------------- #
def load_issue_map() -> dict[str, str]:
    return json.loads(MAP_PATH.read_text(encoding="utf-8")) if MAP_PATH.exists() else {}


def save_issue_map(issue_map: dict[str, str]) -> None:
    MAP_PATH.write_text(json.dumps(issue_map, indent=2, sort_keys=True), encoding="utf-8")


def build_fields(
    item: BacklogItem,
    project_key: str,
    type_ids: dict[str, str],
    issue_map: dict[str, str],
    include_priority: bool,
) -> dict[str, Any]:
    fields: dict[str, Any] = {
        "project": {"key": project_key},
        "issuetype": {"id": type_ids[item.issue_type]},
        "summary": item.summary,
        "description": item.description,
        "labels": list(item.labels),
    }
    if include_priority and item.priority:
        fields["priority"] = {"name": item.priority}
    if item.parent_csv_id:
        fields["parent"] = {"key": issue_map[item.parent_csv_id]}
    return fields


def run_import(items: list[BacklogItem], settings: dict[str, str]) -> None:
    client = JiraClient(settings["JIRA_BASE_URL"], settings["JIRA_EMAIL"], settings["JIRA_API_TOKEN"])
    project_key = settings["JIRA_PROJECT_KEY"]

    try:
        print(f"Authenticated as: {client.myself()['displayName']}")
        project = client.project(project_key)
    except JiraError as exc:
        hint = {401: "check JIRA_EMAIL / JIRA_API_TOKEN", 404: "check JIRA_PROJECT_KEY / JIRA_BASE_URL"}
        sys.exit(f"Cannot connect to Jira ({exc.status}): {hint.get(exc.status, exc.body)}")

    type_ids = {t["name"]: t["id"] for t in project["issueTypes"]}
    needed = {item.issue_type for item in items}
    if missing_types := needed - type_ids.keys():
        sys.exit(f"Project {project_key} lacks issue types {missing_types}. Available: {sorted(type_ids)}")

    issue_map = load_issue_map()
    include_priority = True
    created = skipped = 0

    for n, item in enumerate(items, start=1):
        prefix = f"[{n:>3}/{len(items)}]"
        if item.csv_id in issue_map:
            skipped += 1
            continue

        fields = build_fields(item, project_key, type_ids, issue_map, include_priority)
        try:
            key = client.create_issue(fields)
        except JiraError as exc:
            # Some project layouts hide the Priority field; retry once without it.
            if exc.status == 400 and "priority" in exc.body.lower() and include_priority:
                print("  ! Priority field not available in this project; continuing without it.")
                include_priority = False
                fields.pop("priority", None)
                key = client.create_issue(fields)
            else:
                save_issue_map(issue_map)
                sys.exit(f"{prefix} FAILED on '{item.summary}': {exc}")

        issue_map[item.csv_id] = key
        save_issue_map(issue_map)  # save after each issue so a crash loses nothing
        created += 1
        print(f"{prefix} {key:<8} {item.issue_type:<5} {item.summary}")

    print(f"\nDone. Created {created}, skipped {skipped} (already existed).")
    print(f"Open: {settings['JIRA_BASE_URL'].rstrip('/')}/browse/{project_key}")


def print_plan(items: list[BacklogItem]) -> None:
    issue_map = load_issue_map()
    for item in items:
        status = f"exists as {issue_map[item.csv_id]}" if item.csv_id in issue_map else "to create"
        indent = "    " if item.parent_csv_id else ""
        print(f"{indent}{item.issue_type:<5} {item.summary}  [{status}]")
    print(f"\n{len(items)} items, {sum(i.csv_id not in issue_map for i in items)} to create.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dry-run", action="store_true", help="show the plan without calling Jira")
    args = parser.parse_args()

    items = load_backlog(CSV_PATH)
    if args.dry_run:
        print_plan(items)
    else:
        run_import(items, load_settings(ENV_PATH))


if __name__ == "__main__":
    main()
