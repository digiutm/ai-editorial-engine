"""Shared helpers for the editorial engine scripts.

Every script runs from the repository root, locally or inside GitHub Actions:
    python scripts/<name>.py
"""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent

# The only statuses a content file can have, in order.
STATUSES = ["draft", "approved", "queued", "published"]

FRONT_MATTER = re.compile(r"\A---\s*\n(.*?)\n---\s*\n?(.*)\Z", re.DOTALL)


def load_yaml(relative_path: str) -> dict:
    with open(ROOT / relative_path, encoding="utf-8") as handle:
        return yaml.safe_load(handle) or {}


def read_content(path: Path) -> tuple[dict, str]:
    """Return (front matter, body) for a Markdown file with YAML front matter."""
    text = path.read_text(encoding="utf-8")
    match = FRONT_MATTER.match(text)
    if not match:
        raise ValueError(f"{path}: no front matter block between --- lines")
    meta = yaml.safe_load(match.group(1)) or {}
    return meta, match.group(2)


def write_content(path: Path, meta: dict, body: str) -> None:
    front = yaml.safe_dump(meta, sort_keys=False, allow_unicode=True, width=100).strip()
    path.write_text(f"---\n{front}\n---\n\n{body.lstrip()}", encoding="utf-8")


def set_yaml_field(path: Path, field: str, value: str) -> None:
    """Change one top-level field in a YAML file without losing its comments."""
    text = path.read_text(encoding="utf-8")
    pattern = re.compile(rf"^({re.escape(field)}:\s*).*$", re.MULTILINE)
    if not pattern.search(text):
        raise ValueError(f"{path}: field '{field}' not found")
    path.write_text(pattern.sub(lambda m: m.group(1) + value, text, count=1), encoding="utf-8")


def secret(name: str) -> str | None:
    """Secrets reach scripts as environment variables, never from files."""
    value = os.environ.get(name, "").strip()
    return value or None


def github_output(name: str, value: str) -> None:
    """Pass a value to later workflow steps (no-op when run locally)."""
    target = os.environ.get("GITHUB_OUTPUT")
    if target:
        with open(target, "a", encoding="utf-8") as handle:
            handle.write(f"{name}={value}\n")


def summary(markdown: str) -> None:
    """Add Markdown to the workflow run's summary page (prints when run locally)."""
    target = os.environ.get("GITHUB_STEP_SUMMARY")
    if target:
        with open(target, "a", encoding="utf-8") as handle:
            handle.write(markdown + "\n")
    else:
        print(markdown)


def fail(message: str) -> None:
    print(f"::error::{message}", file=sys.stderr)
    sys.exit(1)
