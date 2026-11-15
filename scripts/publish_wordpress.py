"""Send approved blog posts to WordPress as drafts.

    python scripts/publish_wordpress.py            # real run (needs WP secrets)
    python scripts/publish_wordpress.py --dry-run  # show what would happen

A post is sent when its status is 'approved' and it has no wordpress_id yet. After sending, the
script writes wordpress_id and status 'queued' back into the file, so a post is never sent twice.
A human then reviews the draft inside WordPress and presses Publish.
"""

from __future__ import annotations

import argparse
import base64
import json
import urllib.error
import urllib.request

import markdown

from common import ROOT, load_yaml, read_content, secret, summary, write_content

CHANNELS = load_yaml("config/channels.yml")["wordpress"]


def create_draft(meta: dict, body: str, user: str, password: str) -> int:
    payload = {
        "title": meta["title"],
        "slug": meta["slug"],
        "content": markdown.markdown(body, extensions=["tables"]),
        "excerpt": meta.get("meta_description", ""),
        "status": CHANNELS.get("post_status", "draft"),
    }
    token = base64.b64encode(f"{user}:{password}".encode()).decode()
    request = urllib.request.Request(
        f"{CHANNELS['site_url'].rstrip('/')}/wp-json/wp/v2/posts",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", "Authorization": f"Basic {token}"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.load(response)["id"]
    except urllib.error.HTTPError as problem:
        detail = problem.read().decode(errors="replace")[:300]
        raise SystemExit(f"WordPress answered {problem.code}: {detail}") from problem


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    user = secret(CHANNELS["secrets"]["user"])
    password = secret(CHANNELS["secrets"]["app_password"])
    live = CHANNELS.get("enabled") and user and password and not args.dry_run
    if not live:
        print("Dry run: WordPress is disabled in config/channels.yml or its secrets are missing.")

    sent = []
    for path in sorted((ROOT / "content" / "blog").glob("*.md")):
        meta, body = read_content(path)
        if meta.get("status") != "approved" or meta.get("wordpress_id"):
            continue
        if not live:
            print(f"Would send: {path.name}")
            continue
        post_id = create_draft(meta, body, user, password)
        meta["wordpress_id"] = post_id
        meta["status"] = "queued"
        write_content(path, meta, body)
        sent.append(f"| `{path.name}` | WordPress draft #{post_id} |")
        print(f"Sent {path.name} -> WordPress draft {post_id}")

    if sent:
        summary("### WordPress\n\n| Post | Result |\n|---|---|\n" + "\n".join(sent))


if __name__ == "__main__":
    main()
