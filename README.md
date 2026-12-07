# Friday Session Distributor

Turns Amit Patel's weekly Friday Mastermind (Zoom) into:

1. **Members version**: the full session as ONE video with chapter timestamps, published in the FunnelOS course
   "Weekly Mastermind Session".
2. **Public content**: heavily edited Reels/Shorts and about 5 minute YouTube videos, with
   covers, thumbnails, titles, descriptions and tags, scheduled on YouTube and Instagram.

It runs every Saturday 01:30 IST as a scheduled cloud session. The step-by-step job is in
**[RUNBOOK.md](RUNBOOK.md)**.

```
RUNBOOK.md               weekly job, step by step (read this first)
docs/EDITING-RULES.md    editing brief: hooks, pacing, privacy, QA
studio/                  Remotion editing engine (see studio/README.md)
members/make_full.py     members version: ONE video, silence trim, topic cards, chapters, under 95 MB
members/make_parts.py    helper used by make_full.py to cut each topic
pub/schedule.py          slot picker, ledger recorder, and mandatory cover check
pub/ledger.json          everything already scheduled (prevents double posting)
pub/vidiq_put.sh         resumable upload to vidIQ's signed URL
sessions/<date>/         per-session parts list and video metadata
```

Free tools only: ffmpeg, faster-whisper, Remotion. No paid voice or video APIs.
