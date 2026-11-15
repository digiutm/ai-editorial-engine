"""Turn a carousel's slide copy into a CSV for Canva Bulk Create.

    python scripts/build_carousel_csv.py content/carousels/<slug>/carousel.md

Writes slides.csv next to carousel.md, with one row per slide and the columns
slide, headline, body, alt. In Canva, open your one-slide template, choose Bulk Create, upload the
CSV and connect 'headline' and 'body' to the text boxes. Canva makes one page per row. Export the
pages as PNG, name them slide-01.png, slide-02.png... and put them in the carousel's folder.
"""

from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

from common import ROOT, fail, read_content


def parse_slides(body: str) -> list[dict]:
    rows = []
    blocks = re.split(r"^## Slide (\d+)\s*$", body, flags=re.MULTILINE)
    for number, block in zip(blocks[1::2], blocks[2::2]):
        fields = {"slide": int(number), "headline": "", "body": "", "alt": ""}
        for line in block.strip().splitlines():
            match = re.match(r"^(Headline|Body|Alt):\s*(.*)$", line.strip())
            if match:
                fields[match.group(1).lower()] = match.group(2).strip()
        rows.append(fields)
    return rows


def main() -> None:
    if len(sys.argv) != 2:
        fail("Usage: python scripts/build_carousel_csv.py content/carousels/<slug>/carousel.md")
    path = ROOT / sys.argv[1]
    _, body = read_content(path)
    rows = parse_slides(body)
    if not rows:
        fail(f"{path}: no '## Slide N' sections found")
    target = path.parent / "slides.csv"
    # utf-8-sig adds the byte-order mark spreadsheet tools need to show accents correctly
    with open(target, "w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=["slide", "headline", "body", "alt"])
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} slides to {target.relative_to(Path.cwd()) if target.is_relative_to(Path.cwd()) else target}")


if __name__ == "__main__":
    main()
