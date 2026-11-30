# Troubleshooting

Find the symptom, check the likely cause, apply the fix. To read any run's log: Actions tab >
the workflow > the run > the failed step. From a terminal: `gh run view --log-failed`.

## Workflows

**The scheduled workflow didn't run.**
Cause: disabled after 60 days without activity (public repos), file not on `main`, the repository
is a fork, or GitHub skipped the run under load.
Fix: `gh workflow enable draft-blog.yml`, check the file is on `main`, run it by hand with
`gh workflow run draft-blog.yml`.

**Nothing ran after your very first push.**
Cause: the push that creates a repository's first branch may not start any workflow, even though
the Actions tab lists them all as active.
Fix: start each one once by hand (Actions tab > the workflow > Run workflow, or
`gh workflow run package-skills.yml`). Every push after that triggers them normally.

**It ran at the wrong time.**
Cause: `cron` is UTC unless `timezone` sits inside the same schedule item; or normal delay.
Fix: see `docs/timezones.md`. Move the minute off `:00`.

**"Resource not accessible by integration" or the PR step fails with 403.**
Cause: GitHub Actions isn't allowed to create pull requests.
Fix: Settings > Actions > General > Workflow permissions: choose "Read and write permissions" and
tick "Allow GitHub Actions to create and approve pull requests".

**The "Record what was sent" step can't push to `main`.**
Cause: a branch protection rule or ruleset blocks direct pushes.
Fix: allow GitHub Actions to bypass the rule, or turn off the rule for `main`.

**The validation check doesn't appear on the AI's pull request.**
Cause: by design, pull requests opened with `GITHUB_TOKEN` don't trigger other workflows.
Fix: nothing to fix. The draft workflow runs the check itself and writes the result into the
pull request description. The check runs again as soon as you push an edit to the branch.

**A brief is never picked up again.**
Cause: an old `draft/blog-<slug>` branch still exists (for example, a pull request you closed
without merging).
Fix: delete the branch (`git push origin --delete draft/blog-<slug>`), or tick "Automatically
delete head branches" in Settings > General.

## The AI

**"Claude finished without creating content/blog/...".**
Cause: missing `ANTHROPIC_API_KEY` secret, run out of turns, or the skill wasn't found.
Fix: check the secret exists (Settings > Secrets and variables > Actions). Read the "Draft with
Claude" step log. Raise `--max-turns` if the log ends mid-task.

**The draft ignores the brand voice or a skill rule.**
Cause: the rule is vague, buried, or contradicts another file.
Fix: make the rule specific and testable ("paragraphs of 2-4 sentences", not "keep it short").
Move hard rules into `AGENTS.md`. Add a banned phrase to `brand/banned-words.txt` so the check
catches it every time.

**Voice drifts over months.**
Cause: rules and examples get edited without anyone comparing outputs.
Fix: keep two or three approved posts as reference examples in `brand/voice.md`, and review the
voice file every quarter.

## Publishing

**WordPress answered 401.**
Cause: wrong username, a normal password instead of an Application Password, or a security
plugin or host blocking the `Authorization` header.
Fix: create an Application Password in Users > Profile, store it as `WP_APP_PASSWORD`; test with
the command in `docs/commands.md`.

**WordPress answered 404 on `/wp-json/`.**
Cause: wrong `site_url`, or the REST API is disabled by a plugin.
Fix: open `https://your-site/wp-json/` in a browser; it must return JSON.

**Buffer refused the post.**
Cause: wrong channel ID, an image URL that isn't public, or a disconnected channel.
Fix: list your channels (see `docs/commands.md`) and copy the ID again. Open each image URL in a
private browser window; it must load without a login. Images in a **private** repository are not
public: set `images.public_base_url` to a public host.

**"N slides but M images".**
Fix: add one image per slide, named `slide-01.png`, `slide-02.png`... in the carousel folder.

**A post was sent twice.**
Cause: the "Record what was sent" step failed, so the file never got its ID.
Fix: delete the duplicate in WordPress or Buffer, add the ID to the file's front matter by hand
(`wordpress_id:` or `buffer_post_id:`), set `status: queued`, and fix the push problem above.

**Canva Bulk Create shows broken accents.**
Fix: `slides.csv` is written as UTF-8 with a byte-order mark; upload it as is, don't re-save it
in a spreadsheet tool that changes the encoding.
