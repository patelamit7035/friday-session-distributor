# Friday Session Distributor

Turns Amit Patel's Zoom classes into members lessons. The Friday Mastermind also becomes public
Reels, Shorts, and YouTube videos.

## Friday Mastermind

Every Saturday 01:30 IST. Step by step: **[RUNBOOK.md](RUNBOOK.md)**.

1. **Members version**: the full session as ONE video with chapter timestamps, in the FunnelOS
   course "Weekly Mastermind Session".
2. **Public content**: heavily edited Reels/Shorts and about 5 minute YouTube videos, with
   covers, thumbnails, titles, descriptions and tags, scheduled on YouTube and Instagram.

From 14 Dec 2026 through 8 Jan 2027 the Friday 7:30 PM IST Zoom is the Automated Webinar System,
and the Mastermind is paused. The Saturday Mastermind job checks the webinar id `91261012278`
and the topic `Automated Webinar System - 4 Week Live Challenge`. When that is the Friday
recording, it uploads nothing and posts nothing, and it reports `No Mastermind session this week`.

## Automated Webinar System

A 4 week live program on Zoom (webinar `912 6101 2278`), Monday and Friday 7:30 PM IST. The map
can grow to week 5 or 6 by adding rows. A second cloud session runs every Tuesday and Saturday
at about 02:00 IST, for the class that ended the previous evening. Step by step:
**[RUNBOOK-AWS.md](RUNBOOK-AWS.md)**. Dates, week, session, and module ids:
**[sessions-aws/program.json](sessions-aws/program.json)**.

Members course only (course id `2db14178-7a3c-4523-81bb-753d004bf216`): one full edited video,
then topic clips of about 5 to 7 minutes. Silences and retakes come out. No public Reels or
YouTube from this job.

## Layout

```
RUNBOOK.md               Friday Mastermind job (read this first for that job)
RUNBOOK-AWS.md           Automated Webinar System job
docs/EDITING-RULES.md    editing brief for public videos: hooks, pacing, privacy, QA
studio/                  Remotion editing engine for public videos (see studio/README.md)
members/make_full.py     one joined video, silence trim, topic cards, chapters, under 95 MB
members/make_parts.py    one file per topic (used by make_full, and for a single clip)
pub/schedule.py          slot picker, ledger recorder, and mandatory cover check
pub/ledger.json          public posts already scheduled (prevents double posting)
pub/vidiq_put.sh         resumable upload to vidIQ's signed URL
sessions/<date>/         Mastermind parts list and video metadata
sessions-aws/program.json
sessions-aws/<date>/     webinar parts list, ledger, and report
```

`make_parts.py` and `make_full.py` are shared. With no extra flags they behave as the Mastermind
job always has: title card `FRIDAY MASTERMIND  <label>  TOPIC <n>`, files `partNN.mp4` and
`full.mp4`, one joined video only. The webinar job sets the title card, and passes `--clips`
so each topic is also its own file. See `--help` on either script.

Free tools only: ffmpeg, faster-whisper, Remotion. No paid voice or video APIs.
