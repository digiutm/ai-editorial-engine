"""Find the next approved blog post that still needs a carousel.

    python scripts/carousel_candidates.py

A post qualifies when its status is approved, queued or published, its brief says
repurpose.carousel: true, it has no folder in content/carousels/ yet, and no carousel draft for
it is already waiting for review. Only one post is returned per run, which keeps every run small
and every pull request easy to review.
"""

from __future__ import annotations

import yaml

from common import ROOT, github_output, read_content
from next_brief import open_draft_branches


def wants_carousel(meta: dict) -> bool:
    brief = ROOT / str(meta.get("brief", ""))
    if not brief.is_file():
        return False
    data = yaml.safe_load(brief.read_text(encoding="utf-8")) or {}
    return bool((data.get("repurpose") or {}).get("carousel"))


def main() -> None:
    waiting = open_draft_branches()
    for path in sorted((ROOT / "content" / "blog").glob("*.md")):
        meta, _ = read_content(path)
        slug = meta.get("slug")
        if meta.get("status") not in ("approved", "queued", "published"):
            continue
        if (ROOT / "content" / "carousels" / slug).exists():
            continue
        if f"draft/carousel-{slug}" in waiting or not wants_carousel(meta):
            continue
        print(f"Carousel needed for: {path.relative_to(ROOT).as_posix()}")
        github_output("post", path.relative_to(ROOT).as_posix())
        github_output("slug", slug)
        github_output("found", "true")
        return
    print("No post needs a carousel.")
    github_output("found", "false")


if __name__ == "__main__":
    main()
