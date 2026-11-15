# Monitoring

GitHub emails you when a workflow run fails. It does not email you when a run never starts,
which is how most automation dies: quietly.

## The silent failures

| What happens | Why | How you'd notice |
|---|---|---|
| A schedule stops running | In a **public** repository, scheduled workflows are disabled after 60 days with no repository activity | `health-check.yml` reports the workflow as `disabled_inactivity` |
| A schedule never runs in your copy | Scheduled workflows are disabled by default in **forks** | Use "Use this template", not "Fork" |
| A run is skipped or very late | GitHub can delay or drop scheduled runs under heavy load | Health check: "last draft-blog run was N days ago" |
| A workflow edit never takes effect | Schedules only run from the default branch (`main`) | The Actions tab shows the old schedule |
| Nothing gets drafted | No brief is `ready` | Health check: "No brief is ready" |
| Drafts pile up | Nobody reviewed the pull requests | Health check lists PRs older than `stale_draft_days` |

## The weekly health check

`.github/workflows/health-check.yml` runs every Friday and fails, which sends you GitHub's failure
email, when any of these is true:

- a scheduled workflow is not `active`
- `draft-blog` hasn't run in 8 days, or its last run failed
- a pull request has waited longer than `approval.stale_draft_days` (config/editorial.yml)
- no brief is `ready`

Run it any time from the Actions tab, or with `gh workflow run health-check.yml`.

Its one blind spot: if the health check itself is disabled, it can't report it. Merging a
reviewed draft counts as repository activity, so a repository in weekly use stays active. If you
pause for more than a month, add an outside check such as a calendar reminder or an uptime
service that watches for runs.

## Make sure the emails reach you

GitHub: your profile picture > Settings > Notifications > System > Actions. Choose email and
"Only notify for failed workflows".

## Five numbers worth tracking

Check them monthly, from the pull request list and the run history:

1. **Pieces drafted** per month (merged + closed draft PRs).
2. **Approval rate**: drafts merged ÷ drafts opened. Below about 70% usually means the briefs or
   the skills need work, not the AI.
3. **Edit time** per draft: how long your review takes. It should fall as the skills improve.
4. **Cost per piece**: Claude API spend (Claude Console > Usage) ÷ pieces drafted. GitHub
   Actions minutes are free in public repositories.
5. **On-time rate**: carousels that went live in their planned slot.
