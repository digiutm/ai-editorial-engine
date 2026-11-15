"""Copy the skills in .claude/skills/ to the folders other AI tools read.

    python scripts/sync_skills.py

.claude/skills/ stays the single source. This makes copies in:
    .agents/skills/   (OpenAI Codex and other agents)
    .github/skills/   (GitHub Copilot)
Edit skills only in .claude/skills/, then run this again. Copies are overwritten.
"""

from __future__ import annotations

import shutil

from common import ROOT

SOURCE = ROOT / ".claude" / "skills"
TARGETS = [ROOT / ".agents" / "skills", ROOT / ".github" / "skills"]


def main() -> None:
    skills = [folder for folder in SOURCE.iterdir() if (folder / "SKILL.md").exists()]
    for target in TARGETS:
        if target.exists():
            shutil.rmtree(target)
        for skill in skills:
            shutil.copytree(skill, target / skill.name)
        print(f"Copied {len(skills)} skills to {target.relative_to(ROOT).as_posix()}/")


if __name__ == "__main__":
    main()
