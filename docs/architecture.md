# System architecture

The engine has six layers. Each one does one job, and you can replace any layer without
rebuilding the others.

| Layer | What it is here | Its job |
|---|---|---|
| 1. Source of truth | This GitHub repository | Holds the rules, skills, calendar, drafts and publishing history |
| 2. Skills | `.claude/skills/*/SKILL.md` | Step-by-step instructions any AI can follow |
| 3. AI engine | Claude Code, via `anthropics/claude-code-action` | Reads the rules and skills, writes drafts |
| 4. Scheduler | GitHub Actions (`.github/workflows/`) | Runs each step at the right time |
| 5. Publishers | WordPress (blog drafts), Buffer (social posts) | Put approved content in front of readers |
| 6. Monitor | `health-check.yml`, run summaries, failure emails | Tells you when something stopped |

## The flow, end to end

```
You write a brief (calendar/briefs/*.yml, status: ready)
        │
        ▼  Monday 06:17 local: draft-blog.yml
Claude + /blog-writer ──► branch draft/blog-<slug> ──► pull request
        │
        ▼  YOU review, edit, set status: approved, merge          ◄── human gate 1
main branch
        ├──► publish.yml ──► WordPress draft (you press Publish)    ◄── human gate 2
        └──► draft-carousel.yml
                 Claude + /carousel-writer ──► slides.csv ──► pull request
                         │
                         ▼  YOU design slides in Canva, add PNGs,   ◄── human gate 3
                            set status: approved, merge
                 publish.yml ──► Buffer, scheduled at your local slot time
```

## Status: the one field that drives everything

Every content file carries `status` in its front matter:

| Status | Set by | Meaning |
|---|---|---|
| `draft` | the AI | Waiting for human review |
| `approved` | you, in the pull request | Ready to hand to the publishing tool |
| `queued` | `publish.yml` | Sent to WordPress or Buffer; the ID is recorded |
| `published` | you | Live (optional, for your own records) |

Scripts act only on `approved` files that have no WordPress or Buffer ID yet. That's why a
workflow can run twice without publishing anything twice.

## Why GitHub as the source of truth

- **One version of every rule.** Change `brand/voice.md` once, and every AI and every future
  draft uses the new version.
- **History.** Every change to a rule or a draft is recorded with who made it and when.
- **Review built in.** Pull requests give every draft a place for comments, edits and approval.
- **Portable.** Skills follow the open Agent Skills standard, so Claude, Codex, Gemini CLI and
  Copilot can all read them. See `scripts/sync_skills.py`.
