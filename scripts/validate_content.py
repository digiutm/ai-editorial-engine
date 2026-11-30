"""Quality gate for content files. Runs on every pull request.

    python scripts/validate_content.py                # check everything in content/
    python scripts/validate_content.py FILE [FILE...] # check only these files

Errors fail the check (the pull request shows a red cross). Warnings are listed but don't fail.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from common import ROOT, STATUSES, load_yaml, read_content, summary

CONFIG = load_yaml("config/editorial.yml")


def banned_words() -> list[str]:
    lines = (ROOT / "brand" / "banned-words.txt").read_text(encoding="utf-8").splitlines()
    return [line.strip().lower() for line in lines if line.strip() and not line.startswith("#")]


BANNED = banned_words()


def word_count(text: str) -> int:
    return len(re.findall(r"[A-Za-z0-9À-ɏ'’-]+", text))


# British spellings flagged when config language is en-US (extend the list as you find more).
US_SPELLING = {"colour": "color", "favourite": "favorite", "organise": "organize",
               "behaviour": "behavior", "centre": "center", "personalise": "personalize"}


def check_spelling(text: str, warnings: list) -> None:
    if not str(CONFIG.get("language", "")).lower().startswith("en-us"):
        return
    found = sorted({uk for uk in US_SPELLING if re.search(r"\b" + uk, text)})
    for uk in found:
        warnings.append(f"British spelling '{uk}' in an en-US post; use '{US_SPELLING[uk]}'")


def check_common(meta: dict, body: str, errors: list, warnings: list) -> None:
    for field in ("title", "slug", "status"):
        if not meta.get(field):
            errors.append(f"missing front matter field '{field}'")
    if meta.get("status") and meta["status"] not in STATUSES:
        errors.append(f"status '{meta['status']}' must be one of {', '.join(STATUSES)}")
    text = f"{meta.get('title', '')}\n{meta.get('caption', '')}\n{body}".lower()
    for phrase in BANNED:
        if phrase in text:
            errors.append(f"banned phrase: '{phrase}'")
    check_spelling(text, warnings)
    if "[[link:" in body and meta.get("status") != "draft":
        warnings.append("internal link placeholders [[link: ...]] still in the text")


def check_blog(meta: dict, body: str, errors: list, warnings: list) -> None:
    rules = CONFIG["blog"]
    words = word_count(body)
    if not rules["min_words"] <= words <= rules["max_words"]:
        errors.append(f"{words} words; allowed {rules['min_words']}-{rules['max_words']}")
    title = meta.get("title", "")
    if len(title) > rules["max_title_chars"]:
        errors.append(f"title is {len(title)} characters; max {rules['max_title_chars']}")
    low, high = rules["meta_description_chars"]
    description = meta.get("meta_description", "") or ""
    if not low <= len(description) <= high:
        errors.append(f"meta_description is {len(description)} characters; allowed {low}-{high}")
    keyword = (meta.get("primary_keyword") or "").lower()
    if keyword and keyword not in title.lower():
        warnings.append("primary keyword not in the title")
    if keyword and keyword not in " ".join(body.lower().split()[:120]):
        warnings.append("primary keyword not in the first 100 words")
    headings = [line.lower() for line in body.splitlines() if line.startswith("## ")]
    if keyword and not any(keyword in heading for heading in headings):
        warnings.append("primary keyword not in any H2 heading")
    if not meta.get("sources"):
        warnings.append("no sources listed: fine only if the post makes no factual claims")


def check_carousel(path: Path, meta: dict, body: str, errors: list, warnings: list) -> None:
    rules = CONFIG["carousel"]
    slides = re.split(r"^## Slide \d+\s*$", body, flags=re.MULTILINE)[1:]
    count = len(slides)
    if not rules["min_slides"] <= count <= rules["max_slides"]:
        errors.append(f"{count} slides; allowed {rules['min_slides']}-{rules['max_slides']}")
    for number, slide in enumerate(slides, start=1):
        copy = re.sub(r"^Alt:.*$", "", slide, flags=re.MULTILINE)
        copy = re.sub(r"^(Headline|Body):", "", copy, flags=re.MULTILINE)
        if word_count(copy) > rules["max_words_per_slide"]:
            errors.append(f"slide {number} has {word_count(copy)} words; max {rules['max_words_per_slide']}")
        if not re.search(r"^Alt:\s*\S", slide, flags=re.MULTILINE):
            errors.append(f"slide {number} has no alt text")
    caption = meta.get("caption") or ""
    if not caption.strip():
        errors.append("caption is empty")
    if len(caption) > rules["caption_max_chars"]:
        errors.append(f"caption is {len(caption)} characters; max {rules['caption_max_chars']}")
    if meta.get("status") in ("approved", "queued"):
        images = sorted(path.parent.glob("slide-*.png")) + sorted(path.parent.glob("slide-*.jpg"))
        if len(images) != count:
            errors.append(f"{count} slides but {len(images)} slide images (slide-01.png ...)")


def check_file(path: Path) -> tuple[list, list]:
    errors: list = []
    warnings: list = []
    try:
        meta, body = read_content(path)
    except Exception as problem:  # noqa: BLE001 - report any parsing problem as a failure
        return [str(problem)], []
    check_common(meta, body, errors, warnings)
    if path.parent.name == "blog":
        check_blog(meta, body, errors, warnings)
    elif path.name == "carousel.md":
        check_carousel(path, meta, body, errors, warnings)
    return errors, warnings


def content_files(arguments: list[str]) -> list[Path]:
    if arguments:
        paths = [ROOT / argument for argument in arguments]
        return [p for p in paths if p.suffix == ".md" and p.exists()]
    return sorted((ROOT / "content").rglob("*.md"))


def main() -> None:
    files = content_files(sys.argv[1:])
    if not files:
        summary("### Content check\nNo content files to check.")
        return
    failed = False
    lines = ["### Content check", "", "| File | Result |", "|---|---|"]
    for path in files:
        errors, warnings = check_file(path)
        relative = path.relative_to(ROOT).as_posix()
        if errors:
            failed = True
        notes = [f"❌ {e}" for e in errors] + [f"⚠️ {w}" for w in warnings]
        lines.append(f"| `{relative}` | {'<br>'.join(notes) if notes else '✅ passed'} |")
        for error in errors:
            print(f"::error file={relative}::{error}")
        for warning in warnings:
            print(f"::warning file={relative}::{warning}")
    summary("\n".join(lines))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
