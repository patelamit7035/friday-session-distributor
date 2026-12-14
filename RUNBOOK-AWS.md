# Automated Webinar System: live class to the members course

This is the job a scheduled cloud session runs every **Tuesday and Saturday at about 02:00 IST**.
It publishes the Automated Webinar System class that ended the previous evening (Monday or
Friday, 7:30 PM IST, about 3 to 3.5 hours). The session runs alone. Amit has given a standing
approval to upload and publish the lessons this runbook produces, into this one course, under
the rules below. Do every step. When a step is blocked, finish the rest and report the blocker.

This job does not make Reels, Shorts, or YouTube videos, and it does not post to Instagram or
YouTube. It does not upload anything to the Weekly Mastermind Session course. The Saturday
Mastermind job is [RUNBOOK.md](RUNBOOK.md). That job skips this webinar.

Work dir: `/home/user/zoom/aws/<DATE>/` where DATE is the session date (YYYY-MM-DD).
Repo: this checkout (`friday-session-distributor`). Commit and push the session folder at the end.

Map (source of truth, easy to extend): [sessions-aws/program.json](sessions-aws/program.json).
Read it at the start. Do not hard-code a date that is not in that file.

## Hard rules (never break)

1. **Free tools only.** No ElevenLabs or any paid generation API. Local faster-whisper and ffmpeg
   only. This job does not use the Remotion studio.
2. **Right recording.** Match webinar id `91261012278` (display `912 6101 2278`; ignore spaces
   and hyphens) or Zoom topic `Automated Webinar System - 4 Week Live Challenge` (the topic
   contains `Automated Webinar System`). Do not pick "the longest Friday" or "the longest file".
   A different meeting that happens to be long is not this class.
3. **Right course, right module, once.** Course id `2db14178-7a3c-4523-81bb-753d004bf216`.
   The module id for the date comes from `program.json` (`module_id`). FunnelOS calls that
   module a section: pass it as `section` to `community_add_lesson`. Check the module and the
   ledger before every upload. Never add a second copy of a lesson.
4. **Simple English. Russell Brunson style.** Short sentences. Talk to one person ("you").
   Lead with the result. Specific. One idea per title. Roman script only, no Devanagari.
   Never the em dash or en dash characters anywhere you write (titles, descriptions, the report,
   the ledger, parts.json). A normal hyphen inside a word is fine. The pipe `|` is the separator
   in the title formats below.
5. **No invented facts.** Do not put a number, promise, or link on the lesson that Amit did not
   say. If he names a bonus and no URL was said, write `link needed`. Do not guess the URL.
6. **Vault limit.** Every uploaded mp4 is under 95 MB (the vault rejects files over 100 MB).
7. **Secrets stay out.** Do not commit playUrl values, upload URLs, tokens, or signed links.
   Do not print them in the report.

## 0. Setup

```bash
pip install faster-whisper numpy      # if missing
```
ffmpeg is already required. Network hosts: ssrweb.zoom.us (recording download), huggingface.co
and its CDN hosts (Whisper model), myappzbackend.com (FunnelOS vault upload). If one is refused,
request it through the environment tools and keep going on steps that do not need it.

`git pull` so `sessions-aws/<DATE>/ledger.json` from a previous attempt is on disk before you
upload anything.

## 1. Which session

Times are Asia/Kolkata.

1. DATE is yesterday, the evening the class ended. A Tuesday run takes Monday. A Saturday run
   takes Friday. If the launch prompt names a date, use that date instead.
2. Open `sessions-aws/program.json` and find that DATE. Copy `week`, `session`, `index`, and
   `module_id`. Titles and the title card use `week` and `session` (Monday is session 1 of that
   week, Friday is session 2). `index` is only the running count.
3. If DATE is not in the map, stop. Write the report: `No Automated Webinar System session for <DATE>`.
   Do not pick a nearby date. Do not invent a module id.
4. To extend the program (week 5, week 6, or a replacement date), add one object per live date
   to `sessions` in `program.json`, then commit that file with the session. Each object needs
   `date`, `weekday`, `week`, `session` (1 or 2), the next `index`, `module_id`, `starts`,
   `ends_about`. The module id comes from Amit. If he has not given it, stop and report
   `module id needed`.

Current map (same rows as `program.json`; if they ever differ, the file wins):

| Date | Day | Week | Session | Module id |
| --- | --- | --- | --- | --- |
| 2026-12-14 | Monday | 1 | 1 | `34857aed-9760-49fd-9060-b7b2eb7af628` |
| 2026-12-18 | Friday | 1 | 2 | `db53f62c-6438-4d36-b2eb-e0b5c2770585` |
| 2026-12-21 | Monday | 2 | 1 | `2528ce91-40ac-4246-b84a-9ef63b0c022a` |
| 2026-12-25 | Friday | 2 | 2 | `2c28874e-4d73-4421-9183-617af970818b` |
| 2026-12-28 | Monday | 3 | 1 | `e634f8a6-a256-452d-a0c3-caad8c207360` |
| 2027-01-01 | Friday | 3 | 2 | `dd66b58f-14f9-4028-b41d-9d0e70db97d3` |
| 2027-01-04 | Monday | 4 | 1 | `98ce69e1-fe60-4b11-b3e3-68d1da1850d5` |
| 2027-01-08 | Friday | 4 | 2 | `98685a7a-683a-423f-8e21-5ce720b929fa` |

## 2. Fetch the recording (Zoom_for_Claude connector)

Deadline: **06:00 IST** the morning you are running (Tuesday or Saturday). If the cloud
recording is not ready, retry every 30 minutes until that time, then stop and report. Do not
upload a partial or wrong file.

1. `recordings_list` for DATE and the day before (Zoom sometimes stamps the start in UTC).
2. Keep a recording only when both are true:
   - Identity: meeting id normalizes to `91261012278`, or the Zoom topic contains
     `Automated Webinar System`.
   - The start time falls on DATE in IST (the class starts 19:30 IST).
3. Ignore other meetings that day. Duration is not how you choose between different meetings.
   If the same meeting id has several files (Zoom split the cloud recording), download all of
   them in start order and concat before you edit. If one extra file for that id is under 10
   minutes and the other is the long class, use the long class and mention the short file in
   the report.
4. Ready means the cloud recording is completed and `get_recording_resource` with
   `types=playUrl,transcript` returns a playUrl. The playUrl expires in about 4 hours. Fetch it
   when you download. If curl returns AccessDenied, call `get_recording_resource` again.
5. If it is not ready and the clock is before 06:00 IST, sleep 30 minutes (`sleep 1800`) and
   go back to step 1. If it is still not ready at 06:00 IST, write the report with problem
   `recording not ready by 06:00 IST` and stop. Do not upload anything.
6. Download: `curl -L -o /home/user/zoom/aws/raw/<DATE>.mp4 "<playUrl>"`.
   Several parts of one meeting:
   ```bash
   ffmpeg -f concat -safe 0 -i list.txt -c copy /home/user/zoom/aws/raw/<DATE>.mp4
   ```
7. Audio: `ffmpeg -i /home/user/zoom/aws/raw/<DATE>.mp4 -ac 1 -ar 16000 /home/user/zoom/aws/raw/<DATE>.wav`.

```bash
export SESSION_SRC=/home/user/zoom/aws/raw/<DATE>.mp4
export SESSION_WAV=/home/user/zoom/aws/raw/<DATE>.wav
export SESSION_OUT=/home/user/zoom/aws/<DATE>/edit
```

## 3. Transcript

Zoom's transcript is good for finding topics. It is garbled for exact words. For word timings,
reuse the existing faster-whisper tooling (about 3x realtime, 20-minute chunks):

```bash
cd studio && tools/transcribe_full.sh $SESSION_WAV /home/user/zoom/aws/<DATE>/transcript
```

`studio/tools/transcribe_range.py` is the chunk worker (`large-v3-turbo`, local, no paid API).
Leave the transcript in the work dir. Do not commit it.

## 4. Decide the cuts

Read the transcript. Write `sessions-aws/<DATE>/parts.json`.

One part is one topic, in the order he taught it, from lead generation through the automated
webinar topics he actually covered. Do not invent a topic he did not teach. Skip the waiting
room, "can you hear me" loops, and a trailing goodbye that has no teaching. Keep real Q&A that
teaches.

Aim for a finished clip of about 5 to 7 minutes (the 4 second title card is included). Silence
removal shortens the source a bit, so a talky stretch can start a little longer than 7 minutes.
If one topic is really two ideas, split it into the next part numbers. If a topic is honestly
about 4 minutes, ship 4 minutes. Do not pad. Hard cap: each clip under 95 MB, which a 5 to 7
minute file meets easily.

Title card top line (every clip and the full video), digits, no leading zero:

`AUTOMATED WEBINAR SYSTEM | WEEK <week> | SESSION <session>`

`title` is the topic in simple English, short, result first. `sub` is one line on what the
viewer walks away with. Example shape:

```json
{
  "date": "2026-12-14",
  "label": "14 DEC 2026",
  "week": 1,
  "session": 1,
  "card": "AUTOMATED WEBINAR SYSTEM | WEEK {week} | SESSION {session}",
  "parts": [
    {
      "id": "01",
      "title": "The Lead That Starts Your Webinar",
      "sub": "Who you attract before you ever go live",
      "start": "00:08:10",
      "end": "00:16:40",
      "drop": [["00:09:02", "00:09:18"]]
    }
  ]
}
```

`drop` entries are source timestamps (same clock as `start` and `end`). List obvious mistakes,
retakes, and false starts. The script already shortens silences longer than about 1.2 seconds.
Do not hand-list ordinary pauses. Do list:

- "Let me start again", "cut that", "sorry", "phir se", "wait, wrong screen", and the bad take
  that follows, up to the clean take.
- A sentence he says, then immediately says again cleaner. Keep the clean one.
- A false start where the screen share is not up, once the real demo has begun.

Leave stories, emphasis pauses, and student questions he answers. Keep each drop tight.

`card` may also be passed as `--card` with the same text. The flag wins if both are set. With
neither, the script falls back to the Mastermind line, which is wrong for this job. Set `card`.

Optional output names: `"file": "week1-session1-part01.mp4"` on a part, or `--name` with tokens
`{id}` `{n}` `{slug}` `{week}` `{session}`. Default file names are `part01.mp4`, `part02.mp4`,
which is fine. Lesson titles carry the human name. File names are for you.

## 5. Render

Shared scripts: `members/make_parts.py` (one file per topic) and `members/make_full.py` (joins
them, and with `--clips` also writes each topic under the size cap). Defaults match the
Mastermind job. This job turns the extras on.

```bash
python3 members/make_full.py sessions-aws/<DATE>/parts.json \
  --src "$SESSION_SRC" --wav "$SESSION_WAV" \
  --out "$SESSION_OUT" \
  --max-mb 95 \
  --clips
```

That writes:

- `$SESSION_OUT/full.mp4`, the one full edited class, under 95 MB, with a 4 second title card
  at each topic and `chapters.txt` timestamps.
- `$SESSION_OUT/clips/partNN.mp4` (or your `--name` stems), one topic each, each under 95 MB.
- `$SESSION_OUT/full.json` with chapter lines and clip files.

Re-running resumes. Finished files are kept. To recut one topic after you fix a `drop` range,
delete that chapter file under `$SESSION_OUT/_chapters/` and that clip under `$SESSION_OUT/clips/`,
then run again. To recut a single topic without joining, use per-clip render:

```bash
python3 members/make_parts.py sessions-aws/<DATE>/parts.json \
  --src "$SESSION_SRC" --wav "$SESSION_WAV" \
  --out "$SESSION_OUT/clips" \
  --only 03 --max-mb 95
```

QA, and look at the frames (do not only trust the log):

```bash
ffmpeg -y -ss 1.5 -i "$SESSION_OUT/clips/part01.mp4" -frames:v 1 /tmp/aws-card.png
ffmpeg -y -ss 30 -i "$SESSION_OUT/clips/part01.mp4" -frames:v 1 /tmp/aws-body.png
ffprobe -v error -show_entries format=duration,size -of default=nw=1 "$SESSION_OUT/full.mp4"
```

The card frame must read `AUTOMATED WEBINAR SYSTEM | WEEK <week> | SESSION <session>` plus the
topic. Body text on a shared screen must be readable. `full.mp4` and every clip must be under
95 MB. A finished clip far outside 5 to 7 minutes means the topic split is wrong: fix
`parts.json` and recut that part. The script exits if a file is over the vault limit.

## 6. Words on the lessons

Simple English. Russell Brunson: you, the result, a short sentence, a next step. No em dash,
no en dash. Scan every title and description before upload:

```bash
python3 -c "import pathlib,sys; t=pathlib.Path(sys.argv[1]).read_text(); assert '\u2014' not in t and '\u2013' not in t" /tmp/lesson.txt
```

**Full lesson title** (exact shape): `Week <week> Session <session> | Full Session`
Example: `Week 1 Session 1 | Full Session`

**Part title** (exact shape): `Week <week> Session <session> | Part <n>: <topic>`
Example: `Week 1 Session 1 | Part 1: The Lead That Starts Your Webinar`
`<n>` is 1, 2, 3 with no leading zero. `<topic>` matches the part title.

**Full lesson description:**

```
Week <week>, Session <session> of the Automated Webinar System.

This is the full class, with the long pauses and the false starts cut out. Watch it straight through, or jump to a topic below.

What we covered:
<contents of chapters.txt, one "MM:SS Title" line per topic>

Bonuses from this session:
- <bonus name>: <https url>
- <bonus name>: link needed

In one minute:
<two or three short sentences: what Amit taught, and the one thing to do before the next class>
```

**Part description:** two to four short sentences. What this clip teaches, why it matters, and
where it sits (`Part 3 of Week 1, Session 1`). No bonus list on the parts. The full lesson
carries the bonuses and the session summary.

**Bonuses.** Read the whole transcript for anything Amit gives away: a template, swipe, script,
sheet, drive file, "bonus", "I'll send you", "download this", a URL he reads out. One row per
bonus: the name he used, plus the link if a URL was spoken or shown. If the name is clear and
the link is not, the link is `link needed`. Put this list in the full lesson description and in
the ledger. Do not drop a bonus because the link is missing.

**9 AM headline.** One line, simple English, the single topic of the night. This is the line for
the morning announcement. It is not a paragraph and it is not the lesson title. Example shape:
`How to get the lead that fills your automated webinar`. Put it in the ledger as `headline` and
at the top of the report.

## 7. Upload to FunnelOS (idempotent)

Course id: `2db14178-7a3c-4523-81bb-753d004bf216`.
Section / module id: the `module_id` for DATE.

Order matters. `community_add_lesson` adds at the end of the section. Upload the full video
first, then Part 1, Part 2, and the rest in order.

Before each lesson:

1. Read `sessions-aws/<DATE>/ledger.json` if it exists. If that title already has a `lesson_id`,
   skip the upload. Copy the ids forward and move on.
2. `get_lms_course_details` with `course_id` `2db14178-7a3c-4523-81bb-753d004bf216`. Read the
   lessons already in this section. If this exact title is already there, record its lesson id
   in the ledger and skip the upload.
3. If you cannot see the section's lessons, and the ledger has no lesson id for this title, do
   not guess and do not add a second lesson. Report `could not confirm existing lessons` and
   skip that upload.

Upload flow, same as the Mastermind job. One file at a time:

1. `get_vault_upload_url` with a file name such as `aws-<DATE>-full.mp4` or `aws-<DATE>-part01.mp4`.
2. `curl -X PUT -H 'Content-Type: video/mp4' --data-binary @<file> "<upload_url>"`.
   Wait for 200. Run it in the foreground. If the call ends in Bad Gateway, `query_vault_files`
   for that file name before you request another upload URL.
3. `create_vault_file` (preview, then `confirm: true` with the `preview_token`). Keep the
   `vault_file_id`.
4. `community_add_lesson`: `course` = the course id, `section` = the module id, `type` =
   `upload_video`, `vault_file_id` = the id you just stored, `published` = true, `title` and
   `description` from section 6. Preview, then `confirm: true` with the `preview_token`.
   This publish step is pre-approved for lessons this runbook creates.
5. Write the vault id and lesson id into the ledger immediately. Commit and push
   `sessions-aws/<DATE>/ledger.json` before you start the next file. A crash then cannot
   create a duplicate on the next run.

Do not call `community_add_lesson` for the Weekly Mastermind Session course
(`91ccf984-1c63-5611-bdbb-f49a2e956143`).

## 8. Ledger

Write `sessions-aws/<DATE>/ledger.json` as you go, and push it. Shape:

```json
{
  "program": "Automated Webinar System",
  "date": "2026-12-14",
  "week": 1,
  "session": 1,
  "index": 1,
  "module_id": "34857aed-9760-49fd-9060-b7b2eb7af628",
  "course_id": "2db14178-7a3c-4523-81bb-753d004bf216",
  "webinar_id": "91261012278",
  "status": "published",
  "headline": "How to get the lead that fills your automated webinar",
  "summary": "Two or three short sentences.",
  "bonuses": [
    {"name": "Webinar Script", "link": "https://example.com/script", "status": "linked"},
    {"name": "Ad Swipe File", "link": "", "status": "link needed"}
  ],
  "lessons": [
    {
      "role": "full",
      "title": "Week 1 Session 1 | Full Session",
      "vault_file_id": "",
      "lesson_id": "",
      "file": "full.mp4",
      "mb": 94.2,
      "duration_sec": 7000
    },
    {
      "role": "part",
      "part": 1,
      "title": "Week 1 Session 1 | Part 1: The Lead That Starts Your Webinar",
      "topic": "The Lead That Starts Your Webinar",
      "vault_file_id": "",
      "lesson_id": "",
      "file": "clips/part01.mp4",
      "mb": 40.0,
      "duration_sec": 360
    }
  ],
  "problems": []
}
```

`status` is `published` when every lesson has a lesson id, `partial` when some do, `blocked`
when none could be uploaded. `problems` is a list of short strings. An empty list means a clean
run. A bonus with `link needed` is also a problem line: `Bonus needs a link: <name>`.

## 9. Report and push

Write `sessions-aws/<DATE>/report.md`:

```markdown
# Automated Webinar System | <D Mon YYYY> | Week <w> Session <s>

## 9 AM announcement
<one line headline>

## Lessons
- Week <w> Session <s> | Full Session | lesson <id> | vault <id>
- Week <w> Session <s> | Part 1: <topic> | lesson <id> | vault <id>

## Topics
- Part 1: <one line, the same idea as the 9 AM line when it is the main topic, else the part headline>
- Part 2: <one line>

## Bonuses
- <name>: <url or link needed>

## Problems
- None
```

The Topics lines are headlines, one per clip, so the 9 AM note can name the session in a single
line and still list what was inside.

Commit and push, same finish as the Mastermind job. Add only:

- `sessions-aws/<DATE>/parts.json`
- `sessions-aws/<DATE>/ledger.json`
- `sessions-aws/<DATE>/report.md`
- `sessions-aws/program.json` if you extended the map

Never add mp4, wav, or the transcript. Do not claim a lesson is published unless you have the
lesson id from `community_add_lesson`. If any cover of a public post comes up, ignore it: this
job has no public posts.
