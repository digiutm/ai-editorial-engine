# Claude Code instructions

@AGENTS.md

The line above loads the full rulebook from AGENTS.md. Keep every rule there, not here, so all AI
tools share one version. Claude Code reads skills from `.claude/skills/`, which is also the source
that `scripts/sync_skills.py` copies to the other tools.
