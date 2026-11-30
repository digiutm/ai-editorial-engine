# AI Editorial Engine

A GitHub repository that runs your content workflow: AI drafts blog posts and carousels from
your briefs, you approve them in pull requests, and approved content goes to WordPress and Buffer
at the right local time. Your brand rules and AI skills live here, in one place, so every AI tool
works from the same source of truth.

Companion repository for the book *The AI Editorial Engine* by Ema Abou.

## What it does

1. **You plan.** Write a short brief in `calendar/briefs/` and set `status: ready`.
2. **AI drafts.** Every Monday, Claude reads your brand files and the `blog-writer` skill, drafts
   the post, checks it, and opens a pull request.
3. **You approve.** Edit the draft on GitHub, set `status: approved`, merge.
4. **It's handed off.** The post goes to WordPress as a draft, and Claude drafts a carousel from
   it, with a CSV ready for Canva Bulk Create.
5. **You approve again.** Add the slide images, set `status: approved`, merge. The carousel is
   scheduled in Buffer for your next local posting slot.
6. **It watches itself.** A weekly health check emails you when anything has quietly stopped.

Nothing goes live without a human approval.

## Use it with any AI

One rulebook ([`AGENTS.md`](AGENTS.md)) and one set of skills ([`.claude/skills/`](.claude/skills/))
serve every AI tool. Tools that open the repository read them automatically:

| Tool | Reads the rules from | Reads skills from |
|---|---|---|
| Claude Code | `CLAUDE.md` (imports `AGENTS.md`) | `.claude/skills/` |
| Cursor | `AGENTS.md` | `.claude/skills/`, `.agents/skills/` |
| OpenAI Codex | `AGENTS.md` | `.agents/skills/` |
| Gemini CLI | `GEMINI.md` (imports `AGENTS.md`) | `.agents/skills/` |
| Grok Build | `AGENTS.md` (and `CLAUDE.md`) | `.claude/skills/`, `.agents/skills/` |
| GitHub Copilot | `AGENTS.md` | `.github/skills/` |

Chat apps (claude.ai, ChatGPT, Gemini, Grok) connect to the repository or take uploaded skills;
the book walks through each one. Edit skills only in `.claude/skills/`, then run
`python scripts/sync_skills.py` to refresh the copies; a check fails if a copy drifts.

## Quick start

1. Click **Use this template** (top right) to create your own copy. Don't fork: GitHub disables
   scheduled workflows in forks.
2. Make it yours: edit everything in [`brand/`](brand/) and [`config/`](config/). Start with
   [`config/editorial.yml`](config/editorial.yml) (your timezone) and
   [`brand/voice.md`](brand/voice.md).
3. Add your Claude API key: Settings > Secrets and variables > Actions > New repository secret,
   named `ANTHROPIC_API_KEY` (create a key at https://platform.claude.com).
4. Let workflows open pull requests: Settings > Actions > General > Workflow permissions > select
   "Read and write permissions" and tick "Allow GitHub Actions to create and approve pull
   requests".
5. Test it: Actions tab > **Draft blog post** > Run workflow. A pull request with a draft appears
   within a few minutes.
6. Connect publishing when you're ready: add `WP_USER`, `WP_APP_PASSWORD` and `BUFFER_API_KEY`,
   then set `enabled: true` in [`config/channels.yml`](config/channels.yml).

## Repository map

| Path | What's inside |
|---|---|
| [`AGENTS.md`](AGENTS.md) | The one rulebook every AI reads first |
| [`CLAUDE.md`](CLAUDE.md), [`GEMINI.md`](GEMINI.md) | One-line pointers that load `AGENTS.md` in Claude Code and Gemini CLI |
| `.agents/skills/`, `.github/skills/` | Synced copies of the skills for other tools (never edit these) |
| [`brand/`](brand/) | Voice, audience, offers, banned words |
| [`config/`](config/) | Editorial rules, publishing channels, posting schedule |
| [`.claude/skills/`](.claude/skills/) | `blog-writer`, `carousel-writer`, `fact-checker`, `repurposer` |
| [`calendar/briefs/`](calendar/briefs/) | One YAML brief per planned piece |
| [`content/`](content/) | Drafts and approved content: `blog/`, `carousels/`, `social/` |
| [`examples/`](examples/) | A finished example post and carousel to compare against |
| [`scripts/`](scripts/) | Validation, publishing, scheduling and health-check scripts |
| [`.github/workflows/`](.github/workflows/) | The automation: draft, validate, publish, health check |
| [`docs/`](docs/) | Architecture, timezones, monitoring, troubleshooting, commands |

## Workflows

| Workflow | Runs | Does |
|---|---|---|
| [`draft-blog.yml`](.github/workflows/draft-blog.yml) | Mondays 06:17 London time, or by hand | Drafts the next ready brief, opens a PR |
| [`validate.yml`](.github/workflows/validate.yml) | When a person updates a PR | Checks length, banned words, slides, alt text |
| [`publish.yml`](.github/workflows/publish.yml) | After a merge into `main` | WordPress draft + Buffer schedule |
| [`draft-carousel.yml`](.github/workflows/draft-carousel.yml) | After a blog post is approved | Drafts the carousel and Canva CSV, opens a PR |
| [`health-check.yml`](.github/workflows/health-check.yml) | Fridays 08:23 London time, or by hand | Finds silent failures |

## What it costs

- **GitHub Actions:** free for public repositories. Private repositories include a monthly
  allowance of minutes (2,000 on the Free plan at the time of writing); each draft uses a few
  minutes.
- **Claude API:** pay per use, based on the length of what Claude reads and writes. Check
  Claude Console > Usage after your first few drafts to see your real cost per piece.
- **WordPress, Buffer, Canva:** your existing plans.

## Documentation

- [Architecture and workflow overview](docs/architecture.md)
- [Timezone configuration](docs/timezones.md)
- [Monitoring](docs/monitoring.md)
- [Troubleshooting](docs/troubleshooting.md)
- [Every command](docs/commands.md)

## License

MIT. See [LICENSE](LICENSE). Use it, change it, build your business on it.
