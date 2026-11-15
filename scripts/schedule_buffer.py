"""Schedule approved carousels in Buffer at the right local time.

    python scripts/schedule_buffer.py            # real run (needs BUFFER_API_KEY)
    python scripts/schedule_buffer.py --dry-run  # show what would happen, with times

A carousel is sent when its status is 'approved', it has no buffer_post_id yet, and every slide
has an image (slide-01.png, slide-02.png...). The publish time is the carousel's own 'publish_at'
(local time) or, if empty, the next free slot from config/schedule.yml. Local times are converted
to UTC using the timezone in config/editorial.yml, so daylight saving is handled automatically.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from common import ROOT, load_yaml, read_content, secret, summary, write_content

EDITORIAL = load_yaml("config/editorial.yml")
CHANNELS = load_yaml("config/channels.yml")
SCHEDULE = load_yaml("config/schedule.yml")
LOCAL = ZoneInfo(EDITORIAL["timezone"])
WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]

MUTATION = """
mutation CreatePost($input: CreatePostInput!) {
  createPost(input: $input) {
    ... on PostActionSuccess { post { id dueAt } }
    ... on MutationError { message }
  }
}
"""


def next_slots(after: datetime, taken: set[datetime]):
    """Yield upcoming local slot times from config/schedule.yml, skipping taken ones."""
    slots = SCHEDULE.get("carousel_slots") or {}
    day = after.astimezone(LOCAL).date()
    for offset in range(0, 60):
        current = day + timedelta(days=offset)
        clock = slots.get(WEEKDAYS[current.weekday()])
        if not clock:
            continue
        hour, minute = (int(part) for part in str(clock).split(":"))
        moment = datetime(current.year, current.month, current.day, hour, minute, tzinfo=LOCAL)
        if moment > after and moment not in taken:
            yield moment


def publish_time(meta: dict, now: datetime, taken: set[datetime]) -> datetime:
    if meta.get("publish_at"):
        local = datetime.strptime(str(meta["publish_at"]), "%Y-%m-%d %H:%M").replace(tzinfo=LOCAL)
        if local <= now:
            raise SystemExit(f"{meta['slug']}: publish_at {meta['publish_at']} is in the past")
        return local
    try:
        return next(next_slots(now + timedelta(hours=1), taken))
    except StopIteration:
        raise SystemExit("No free carousel slot in the next 60 days: check config/schedule.yml")


def image_urls(folder: Path) -> list[str]:
    repository = os.environ.get("GITHUB_REPOSITORY", "{owner}/{repo}")
    owner, repo = repository.split("/", 1)
    base = CHANNELS["images"]["public_base_url"].format(owner=owner, repo=repo).rstrip("/")
    images = sorted(folder.glob("slide-*.png")) + sorted(folder.glob("slide-*.jpg"))
    return [f"{base}/{image.relative_to(ROOT).as_posix()}" for image in images]


def send(api_key: str, post_input: dict) -> dict:
    request = urllib.request.Request(
        CHANNELS["buffer"]["api_url"],
        data=json.dumps({"query": MUTATION, "variables": {"input": post_input}}).encode(),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            result = json.load(response)
    except urllib.error.HTTPError as problem:
        raise SystemExit(f"Buffer answered {problem.code}: {problem.read().decode()[:300]}")
    if result.get("errors"):
        raise SystemExit(f"Buffer error: {result['errors'][0].get('message')}")
    outcome = result["data"]["createPost"]
    if "message" in outcome:
        raise SystemExit(f"Buffer refused the post: {outcome['message']}")
    return outcome["post"]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    buffer = CHANNELS["buffer"]
    api_key = secret(buffer["secrets"]["api_key"])
    live = buffer.get("enabled") and api_key and not args.dry_run
    if not live:
        print("Dry run: Buffer is disabled in config/channels.yml or BUFFER_API_KEY is missing.")

    now = datetime.now(timezone.utc)
    taken: set[datetime] = set()
    rows = []
    for path in sorted((ROOT / "content" / "carousels").glob("*/carousel.md")):
        meta, body = read_content(path)
        if meta.get("status") != "approved" or meta.get("buffer_post_id"):
            continue
        slides = len(re.findall(r"^## Slide \d+\s*$", body, flags=re.MULTILINE))
        urls = image_urls(path.parent)
        if len(urls) != slides:
            raise SystemExit(f"{path}: {slides} slides but {len(urls)} images")
        when = publish_time(meta, now, taken)
        taken.add(when)
        due_utc = when.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
        local_label = when.strftime("%a %d %b %H:%M %Z")
        channel = meta.get("channel", "instagram")

        if not live:
            print(f"Would schedule {path.parent.name} on {channel}: {local_label} = {due_utc}")
            continue

        post_input = {
            "text": meta["caption"].strip(),
            "channelId": buffer["channels"][channel],
            "schedulingType": "automatic",
            "mode": "customScheduled",
            "dueAt": due_utc,
            "aiAssisted": True,
            "assets": [{"image": {"url": url}} for url in urls],
        }
        if channel == "instagram":
            post_input["metadata"] = {"instagram": {"type": "post", "shouldShareToFeed": True}}
        post = send(api_key, post_input)
        meta["buffer_post_id"] = post["id"]
        meta["status"] = "queued"
        meta["scheduled_for"] = due_utc
        write_content(path, meta, body)
        rows.append(f"| `{path.parent.name}` | {local_label} ({due_utc}) |")

    if rows:
        summary("### Buffer\n\n| Carousel | Scheduled for |\n|---|---|\n" + "\n".join(rows))


if __name__ == "__main__":
    main()
