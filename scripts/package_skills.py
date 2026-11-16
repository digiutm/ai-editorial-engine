"""Package each skill as a ZIP for chat apps that take uploads (Claude, ChatGPT).

    python scripts/package_skills.py

Writes dist/<skill-name>.zip for every folder in .claude/skills/. Each ZIP contains the skill
folder itself (for example blog-writer/SKILL.md), which is the layout Claude's "Upload skill"
expects. The workflow .github/workflows/package-skills.yml runs this on every skill change and
publishes the ZIPs on the repository's "skills-latest" release, so the download links never change:

    https://github.com/<owner>/<repo>/releases/download/skills-latest/<skill-name>.zip
"""

from __future__ import annotations

import zipfile

from common import ROOT

SOURCE = ROOT / ".claude" / "skills"
DIST = ROOT / "dist"


def main() -> None:
    DIST.mkdir(exist_ok=True)
    for skill in sorted(folder for folder in SOURCE.iterdir() if (folder / "SKILL.md").exists()):
        target = DIST / f"{skill.name}.zip"
        with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
            for path in sorted(skill.rglob("*")):
                if path.is_file():
                    archive.write(path, path.relative_to(SOURCE).as_posix())
        print(f"Packaged {target.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
