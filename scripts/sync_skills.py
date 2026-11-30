"""Copy the skills in .claude/skills/ to the folders other AI tools read.

    python scripts/sync_skills.py

.claude/skills/ stays the single source. This makes copies in:
    .agents/skills/   (OpenAI Codex, Gemini CLI; Cursor and Grok Build read it too)
    .github/skills/   (GitHub Copilot)
Claude Code, Cursor and Grok Build also read .claude/skills/ directly, so two copies cover
every tool in the book. Edit skills only in .claude/skills/, run this script,
and commit the copies so cloud-based tools see them too. Copies are overwritten.

    python scripts/sync_skills.py --check   # exit with an error if any copy is out of date
"""

from __future__ import annotations

import shutil

from common import ROOT

SOURCE = ROOT / ".claude" / "skills"
TARGETS = [ROOT / folder / "skills" for folder in (".agents", ".github")]


def snapshot(folder):
    """Every file under a folder with its bytes, so two folders can be compared."""
    if not folder.exists():
        return {}
    return {p.relative_to(folder).as_posix(): p.read_bytes()
            for p in sorted(folder.rglob("*")) if p.is_file()}


def main() -> None:
    import sys
    skills = [folder for folder in SOURCE.iterdir() if (folder / "SKILL.md").exists()]
    if "--check" in sys.argv:
        source = snapshot(SOURCE)
        stale = [t.relative_to(ROOT).as_posix() for t in TARGETS if snapshot(t) != source]
        if stale:
            raise SystemExit("Out of date: " + ", ".join(stale) + ". Run python scripts/sync_skills.py")
        print("All skill copies match .claude/skills/.")
        return
    for target in TARGETS:
        if target.exists():
            shutil.rmtree(target)
        for skill in skills:
            shutil.copytree(skill, target / skill.name)
        print(f"Copied {len(skills)} skills to {target.relative_to(ROOT).as_posix()}/")


if __name__ == "__main__":
    main()
