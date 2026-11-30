# Gemini CLI instructions

@./AGENTS.md

The line above loads the full rulebook from AGENTS.md. Keep every rule there, not here, so all AI
tools share one version. Gemini CLI reads skills from `.agents/skills/`, a copy made by
`scripts/sync_skills.py`; edit skills only in `.claude/skills/`.
