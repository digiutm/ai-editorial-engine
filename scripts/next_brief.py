"""Find the next brief to draft, or mark a brief as drafted.

    python scripts/next_brief.py                      # print the next ready brief
    python scripts/next_brief.py --brief <path>       # use this brief instead
    python scripts/next_brief.py --mark-drafted <path>

The next brief is the 'ready' brief with the earliest 'due' date (briefs without a due date
come last, in alphabetical order of file name). A brief whose draft is already waiting for review
(a branch called draft/blog-<slug> exists on GitHub) is skipped, so it is never drafted twice.
"""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

import yaml

from common import ROOT, fail, github_output, set_yaml_field

BRIEFS = ROOT / "calendar" / "briefs"


def open_draft_branches() -> set[str]:
    """Names of draft branches on GitHub (empty when offline or run outside a clone)."""
    result = subprocess.run(
        ["git", "ls-remote", "--heads", "origin", "draft/*"],
        capture_output=True, text=True, cwd=ROOT, check=False,
    )
    return {line.split("refs/heads/", 1)[1] for line in result.stdout.splitlines() if "refs/heads/" in line}


def ready_briefs() -> list[Path]:
    waiting = open_draft_branches()
    found = []
    for path in sorted(BRIEFS.glob("*.yml")):
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        if data.get("status") != "ready":
            continue
        if f"draft/blog-{data.get('slug')}" in waiting:
            print(f"Skipping {path.name}: its draft is already waiting for review.")
            continue
        found.append((str(data.get("due") or "9999-12-31"), path.name, path))
    return [path for _, _, path in sorted(found)]


def describe(path: Path) -> None:
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    slug = data.get("slug")
    if not slug:
        fail(f"{path}: brief has no slug")
    relative = path.relative_to(ROOT).as_posix()
    print(f"Next brief: {relative} (slug: {slug})")
    github_output("brief", relative)
    github_output("slug", slug)
    github_output("found", "true")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--brief", help="draft this brief instead of the next ready one")
    parser.add_argument("--mark-drafted", metavar="PATH", help="set a brief's status to drafted")
    args = parser.parse_args()

    if args.mark_drafted:
        set_yaml_field(ROOT / args.mark_drafted, "status", "drafted")
        print(f"Marked as drafted: {args.mark_drafted}")
        return

    if args.brief:
        path = ROOT / args.brief
        if not path.exists():
            fail(f"Brief not found: {args.brief}")
        describe(path)
        return

    briefs = ready_briefs()
    if not briefs:
        print("No brief with status 'ready'. Nothing to draft.")
        github_output("found", "false")
        return
    describe(briefs[0])


if __name__ == "__main__":
    main()
