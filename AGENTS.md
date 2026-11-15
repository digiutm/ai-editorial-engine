# Instructions for AI agents

This repository follows one rulebook for every AI tool. The full rules are in
[CLAUDE.md](CLAUDE.md); read it before doing anything else. Codex, Gemini CLI, GitHub Copilot and
other agents that look for `AGENTS.md` start here and follow the same rules.

Skills live in `.claude/skills/`. Each skill is a folder with a `SKILL.md` file in the open Agent
Skills format. If your tool looks for skills elsewhere (`.agents/skills/` or `.github/skills/`),
run `python scripts/sync_skills.py` to copy them there.
