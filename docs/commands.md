# Commands

Run these from the repository folder. `gh` is the GitHub CLI (https://cli.github.com); log in once
with `gh auth login`.

## Set up

| Command | What it does |
|---|---|
| `pip install -r requirements.txt` | Installs the three Python packages the scripts use |
| `gh secret set ANTHROPIC_API_KEY` | Stores your Claude API key as a repository secret (it asks for the value) |
| `gh secret set WP_USER` / `gh secret set WP_APP_PASSWORD` | Stores WordPress credentials |
| `gh secret set BUFFER_API_KEY` | Stores your Buffer API key |
| `gh secret list` | Shows which secrets exist (never their values) |

## Run and watch workflows

| Command | What it does |
|---|---|
| `gh workflow list --all` | Lists every workflow and whether it is active |
| `gh workflow run draft-blog.yml` | Drafts the next ready brief now |
| `gh workflow run draft-blog.yml -f brief=calendar/briefs/my-topic.yml` | Drafts one specific brief |
| `gh workflow run health-check.yml` | Runs the health check now |
| `gh run list --limit 10` | Shows the latest runs and their results |
| `gh run watch` | Follows a run live until it finishes |
| `gh run view --log-failed` | Shows only the log lines of the step that failed |
| `gh run rerun <run-id> --failed` | Re-runs only the failed jobs of a run |
| `gh workflow enable draft-blog.yml` | Switches a disabled workflow back on |
| `gh api repos/{owner}/{repo}/actions/workflows/draft-blog.yml --jq .state` | Prints `active`, `disabled_inactivity` or `disabled_manually` |

## Review drafts

| Command | What it does |
|---|---|
| `gh pr list` | Lists drafts waiting for review |
| `gh pr checkout <number>` | Opens a draft's branch locally so you can edit it |
| `gh pr merge <number> --squash --delete-branch` | Approves and merges a draft (set `status: approved` first) |

## Scripts (local, no AI involved)

| Command | What it does |
|---|---|
| `python scripts/next_brief.py` | Shows which brief would be drafted next |
| `python scripts/validate_content.py` | Checks every content file against the rules |
| `python scripts/build_carousel_csv.py content/carousels/<slug>/carousel.md` | Makes the Canva CSV |
| `python scripts/publish_wordpress.py --dry-run` | Shows which posts would go to WordPress |
| `python scripts/schedule_buffer.py --dry-run` | Shows each carousel's local and UTC publish time |
| `python scripts/health_check.py` | Runs the health check from your computer |
| `python scripts/sync_skills.py` | Copies skills to `.agents/skills/` and `.github/skills/` |

## Claude Code on your computer

| Command | What it does |
|---|---|
| `claude` | Opens Claude Code in this folder; it reads `CLAUDE.md` automatically |
| `/blog-writer calendar/briefs/my-topic.yml` | Runs the blog skill inside Claude Code |
| `claude -p "/carousel-writer content/blog/my-post.md"` | Runs a skill once, without the chat |

## Test the publishing connections

WordPress (should return your user as JSON; `-u` takes username:application-password):

```
curl -u "USERNAME:APP PASSWORD" https://your-site.com/wp-json/wp/v2/users/me
```

Buffer channel IDs take two calls. First, your organization ID:

```
curl -X POST https://api.buffer.com \
  -H "Authorization: Bearer YOUR_BUFFER_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"query":"query { account { organizations { id name } } }"}'
```

Then the channels in that organization (copy each `id` into `config/channels.yml`):

```
curl -X POST https://api.buffer.com \
  -H "Authorization: Bearer YOUR_BUFFER_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"query":"query { channels(input: { organizationId: \"YOUR_ORG_ID\" }) { id name service } }"}'
```

Buffer's API Explorer at https://developers.buffer.com runs the same queries in the browser.
