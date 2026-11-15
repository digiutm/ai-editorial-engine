"""Weekly health check: catches the failures that make no noise.

    python scripts/health_check.py

Needs the GitHub CLI (gh), which is preinstalled on GitHub's runners. Locally, log in first with
'gh auth login'. Exits with an error when something needs attention, so GitHub emails you.
"""

from __future__ import annotations

import json
import subprocess
from datetime import datetime, timedelta, timezone

import yaml

from common import ROOT, load_yaml, summary

EDITORIAL = load_yaml("config/editorial.yml")
SCHEDULED = ["draft-blog.yml", "health-check.yml"]
EXPECTED_DRAFT_RUN_DAYS = 8   # draft-blog runs weekly; allow one day of slack


def gh(*arguments: str):
    result = subprocess.run(["gh", *arguments], capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "gh command failed")
    return json.loads(result.stdout) if result.stdout.strip() else None


def main() -> None:
    problems: list[str] = []
    notes: list[str] = []
    now = datetime.now(timezone.utc)

    # 1. Are the scheduled workflows still switched on?
    for workflow in SCHEDULED:
        try:
            state = gh("api", f"repos/{{owner}}/{{repo}}/actions/workflows/{workflow}")["state"]
        except RuntimeError as error:
            problems.append(f"Couldn't read `{workflow}`: {error}")
            continue
        if state != "active":
            problems.append(f"`{workflow}` is **{state}**. Fix: `gh workflow enable {workflow}`")

    # 2. Did the drafting workflow actually run recently, and did it succeed?
    runs = gh("run", "list", "--workflow", "draft-blog.yml", "--limit", "5",
              "--json", "createdAt,conclusion,event,url") or []
    if not runs:
        problems.append("`draft-blog.yml` has never run.")
    else:
        last = runs[0]
        started = datetime.fromisoformat(last["createdAt"].replace("Z", "+00:00"))
        if now - started > timedelta(days=EXPECTED_DRAFT_RUN_DAYS):
            problems.append(f"Last `draft-blog` run was {(now - started).days} days ago.")
        if last["conclusion"] not in ("success", None, ""):
            problems.append(f"Last `draft-blog` run ended with **{last['conclusion']}**: {last['url']}")

    # 3. Are drafts waiting too long for review?
    stale_days = EDITORIAL["approval"]["stale_draft_days"]
    pulls = gh("pr", "list", "--state", "open", "--json", "number,title,createdAt,url") or []
    for pull in pulls:
        age = now - datetime.fromisoformat(pull["createdAt"].replace("Z", "+00:00"))
        if age > timedelta(days=stale_days):
            problems.append(f"PR #{pull['number']} \"{pull['title']}\" waiting {age.days} days")

    # 4. Is there anything left to draft?
    ready = 0
    for path in (ROOT / "calendar" / "briefs").glob("*.yml"):
        if (yaml.safe_load(path.read_text(encoding="utf-8")) or {}).get("status") == "ready":
            ready += 1
    if ready == 0:
        problems.append("No brief is `ready`: next week's draft run will have nothing to write.")
    else:
        notes.append(f"{ready} brief(s) ready to draft.")

    lines = ["### Editorial engine health check", ""]
    lines += [f"- ❌ {p}" for p in problems] or ["- ✅ Everything looks healthy."]
    lines += [f"- {n}" for n in notes]
    summary("\n".join(lines))
    if problems:
        raise SystemExit(f"{len(problems)} problem(s) found. See the run summary.")


if __name__ == "__main__":
    main()
