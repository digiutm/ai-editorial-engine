# Timezone configuration

There are two clocks in this system, and most scheduling mistakes come from mixing them up.

| Clock | Controls | Set in |
|---|---|---|
| **Preparation clock** | When GitHub Actions *runs* a workflow (drafting, health check) | `cron` + `timezone` in `.github/workflows/*.yml` |
| **Audience clock** | When readers *see* a post | `config/editorial.yml` `timezone` + `config/schedule.yml` slots, or `publish_at` |

A drafting run at 06:17 doesn't need to be exact; a carousel going live at 09:30 does. So exact
times are sent to Buffer as UTC timestamps, and GitHub Actions only does the preparation.

## Workflow schedules (the preparation clock)

By default, GitHub reads every `cron` line as **UTC**. Since 19 March 2026 you can add an IANA
`timezone` to each schedule entry, and GitHub handles daylight saving for you:

```yaml
on:
  schedule:
    - cron: "17 6 * * 1"          # minute hour day-of-month month day-of-week
      timezone: "Europe/London"   # indented under the same "-" item as cron
```

Common mistakes:

- **`timezone` at the wrong indent.** It must sit inside the same list item as `cron`. A
  `timezone` placed elsewhere is ignored and the schedule silently runs in UTC.
- **Running exactly on the hour.** GitHub warns that scheduled runs can be delayed during busy
  periods, and the start of every hour is the busiest. Pick an odd minute such as `:17` or `:43`.
- **Expecting precision.** Scheduled runs can start late, and some users reported longer delays
  after switching to the `timezone` field (GitHub Community discussions, April-May 2026). Never
  rely on a workflow's start time for anything the audience sees.
- **Older setups.** Without the `timezone` field, convert by hand and remember daylight saving:
  09:00 in New York is 13:00 UTC in summer and 14:00 UTC in winter.

Cron cheat sheet (fields: minute, hour, day of month, month, day of week; Sunday = 0):

| Cron | Runs |
|---|---|
| `17 6 * * 1` | Mondays at 06:17 |
| `43 7 * * 1-5` | Weekdays at 07:43 |
| `23 8 1 * *` | The 1st of every month at 08:23 |
| `*/30 * * * *` | Every 30 minutes (the shortest allowed interval is 5 minutes) |

## Publish times (the audience clock)

1. Set your audience's timezone once in `config/editorial.yml`, for example `"America/New_York"`.
   Use an IANA name, not an abbreviation such as EST, because abbreviations don't handle daylight
   saving.
2. Set weekly slots in `config/schedule.yml` (local time), or give a carousel its own
   `publish_at: "2026-12-03 09:30"` (also local time).
3. `scripts/schedule_buffer.py` converts the local time to UTC for that exact date and sends it
   to Buffer as `dueAt`. A Tuesday 09:30 slot in London becomes 09:30 UTC in winter and 08:30 UTC
   in summer, with no change from you.

Check the result before trusting it:

```
python scripts/schedule_buffer.py --dry-run
```

It prints each approved carousel with its local time and the UTC time it would send.

## More than one market

Run one repository per market or brand when audiences live in different timezones. Each
repository then has one `timezone`, its own slots and its own Buffer channels, and nothing can
publish to the wrong audience at the wrong hour.
