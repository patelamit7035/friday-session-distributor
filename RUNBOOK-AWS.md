# Automated Webinar System: members course, YouTube, and Instagram

This is the job a scheduled cloud session runs every **Tuesday and Saturday at about 02:00 IST**.
It publishes the Automated Webinar System class that ended the previous evening (Monday or
Friday, 7:30 PM IST, about 3 to 3.5 hours). The session runs alone. Amit has given a standing
approval to upload and publish the members lessons, and to schedule the public YouTube long
videos, YouTube Shorts, and Instagram Reels, that this runbook produces, under the rules below.
Do every step. When a step is blocked, finish the rest and report the blocker.

**Public videos are required for every AWS session (Amit, 19 Dec 2026).** EVERY Automated
Webinar System (AWS) session must also produce public YouTube long videos (scheduled 8:00 PM
IST), YouTube Shorts (scheduled 10:00 AM IST), and Instagram Reels (scheduled 10:00 AM IST).
That includes W1S1 on 14 Dec 2026, W1S2 on 18 Dec 2026, and all future AWS sessions. Members
lessons alone are not a finished run. If an earlier AWS session still has no public videos in
`pub/ledger.json`, produce and schedule those public videos as well.

This job does not upload anything to the Weekly Mastermind Session course. The Saturday
Mastermind job is [RUNBOOK.md](RUNBOOK.md). That job skips this webinar.

Work dir: `/home/user/zoom/aws/<DATE>/` where DATE is the session date (YYYY-MM-DD).
Repo: this checkout (`friday-session-distributor`). Commit and push the session folder at the end.

Map (source of truth, easy to extend): [sessions-aws/program.json](sessions-aws/program.json).
Read it at the start. Do not hard-code a date that is not in that file.

## Hard rules (never break)

1. **Free tools for edit and transcript.** No ElevenLabs or any paid voice or video API. Local
   faster-whisper and ffmpeg for members lessons. Public YouTube long videos, YouTube Shorts,
   and Instagram Reels use Pro Studio zero-blur HQ editing (see the public section below).
   Custom thumbnails and covers are generated in ChatGPT from Amit's photos. That ChatGPT
   image step is required. Do not skip it to stay on local tools only.
2. **Right recording.** Match webinar id `91261012278` (display `912 6101 2278`; ignore spaces
   and hyphens) or Zoom topic `Automated Webinar System - 4 Week Live Challenge` (the topic
   contains `Automated Webinar System`). Do not pick "the longest Friday" or "the longest file".
   A different meeting that happens to be long is not this class.
3. **Right course, right module, once.** Course id `2db14178-7a3c-4523-81bb-753d004bf216`.
   The module id for the date comes from `program.json` (`module_id`). FunnelOS calls that
   module a section: pass it as `section` to `community_add_lesson`. Each module gets exactly
   two lessons, in this order: the full edited video, then the notes PDF. No topic part
   lessons, and no part clips. Check the module and the ledger before every upload. Never add
   a second copy of a lesson.
4. **Simple English. Russell Brunson style.** Short sentences. Talk to one person ("you").
   Lead with the result. Specific. One idea per title. Roman script only, no Devanagari.
   Never the em dash or en dash characters anywhere you write (titles, descriptions, the notes
   PDF, the report, the ledger, parts.json). A normal hyphen inside a word is fine. The pipe
   `|` is the separator in the full-video title below. Never the word Free. Do not claim a
   result is guaranteed, or that it happens in every case.
5. **No invented facts.** Do not put a number, promise, or link on the lesson that Amit did not
   say. If he names a bonus and no URL was said, write `link needed`. Do not guess the URL.
6. **Vault limit.** Every uploaded mp4 is under 95 MB (the vault rejects files over 100 MB).
7. **Secrets stay out.** Do not commit playUrl values, upload URLs, tokens, or signed links.
   Do not print them in the report.
8. **Public content for every AWS session (Amit, 19 Dec 2026).** Produce and schedule public
   YouTube long videos at 8:00 PM IST, YouTube Shorts at 10:00 AM IST, and Instagram Reels at
   10:00 AM IST. Follow every quality and publishing rule in the public section below.
   Public videos contain only Amit's own voice and face. Never a participant's face, voice,
   name, business, numbers, or a chat panel with names.
9. **Separate Zoom files for public edits.** Use `speaker.mp4` for the face and `screen.mp4`
   for the screen. Never upscale the combined file. No circular face bubble.
10. **YouTube goes through YouTube Studio.** Upload and schedule YouTube long videos and
    YouTube Shorts directly in YouTube Studio in the signed-in box browser. Never publish
    YouTube through vidIQ. vidIQ publish triggers `youtube_mfa` verification prompts. Use
    vidIQ for SEO research and channel reads only. Instagram Reels continue to be scheduled
    via vidIQ or Instagram directly.
11. **Privacy audit is mandatory.** Zero phone numbers, emails, private keys, or participant
    PII on any public video, title, description, tag, thumbnail, cover, or caption. Any
    privacy breach is an automatic fail.

## 0. Setup

```bash
pip install faster-whisper numpy      # if missing
```
ffmpeg is already required. Network hosts: ssrweb.zoom.us (recording download), huggingface.co
and its CDN hosts (Whisper model), myappzbackend.com (FunnelOS vault upload), studio.youtube.com
and youtube.com (YouTube Studio upload and schedule), mcp.vidiq.com (vidIQ SEO research, channel
reads, and Instagram Reels), chatgpt.com (custom thumbnails and covers). If one is refused,
request it through the environment tools and keep going on steps that do not need it.

`git pull` so `sessions-aws/<DATE>/ledger.json` from a previous attempt is on disk before you
upload anything.

## 1. Which session

Times are Asia/Kolkata.

1. DATE is yesterday, the evening the class ended. A Tuesday run takes Monday. A Saturday run
   takes Friday. If the launch prompt names a date, use that date instead.
2. Open `sessions-aws/program.json` and find that DATE. Copy `week`, `session`, `index`, and
   `module_id`. Titles and the title card use `week` and `session` exactly as the file says.
   Week and session follow the lesson sequence, not the weekday: a cancelled or moved class
   shifts every later date, so a Friday can be session 1 and a Monday can be session 2. Never
   work out week or session from the weekday. `index` is only the running count.
   If the row has `"status": "cancelled"`, stop and write the report:
   `Class on <DATE> was cancelled. Nothing to publish.`
   Before you upload, check what Amit says on the recording (he usually names the week and
   session near the start). If his words and `program.json` disagree, do not upload or publish
   anything. Finish the edit with the file's labels, set the ledger status to `blocked`, and add
   the problem line `Week or session on the recording does not match program.json: <both>`.
3. If DATE is not in the map, stop. Write the report: `No Automated Webinar System session for <DATE>`.
   Do not pick a nearby date. Do not invent a module id.
4. To extend the program (week 5, week 6, or a replacement date), add one object per live date
   to `sessions` in `program.json`, then commit that file with the session. Each object needs
   `date`, `weekday`, `week`, `session` (1 or 2, the next module in the lesson sequence), the
   next `index`, `module_id`, `starts`, `ends_about`. The module id comes from Amit or from
   the matching module in the course. If it is not known, stop and report `module id needed`.
   Only add a date Amit has confirmed. `pending` in `program.json` lists dates he has not
   confirmed; do not use them.

Current map (same rows as `program.json`; if they ever differ, the file wins):

| Date | Day | Week | Session | Module id |
| --- | --- | --- | --- | --- |
| 2026-12-14 | Monday | 1 | 1 | `34857aed-9760-49fd-9060-b7b2eb7af628` |
| 2026-12-18 | Friday | 1 | 2 | `db53f62c-6438-4d36-b2eb-e0b5c2770585` |
| 2026-12-21 | Monday | 2 | 1 | `2528ce91-40ac-4246-b84a-9ef63b0c022a` |
| 2026-12-25 | Friday | cancelled | cancelled | none (moved to 28 Dec) |
| 2026-12-28 | Monday | 2 | 2 | `2c28874e-4d73-4421-9183-617af970818b` |
| 2027-01-01 | Friday | 3 | 1 | `e634f8a6-a256-452d-a0c3-caad8c207360` |
| 2027-01-04 | Monday | 3 | 2 | `dd66b58f-14f9-4028-b41d-9d0e70db97d3` |
| 2027-01-08 | Friday | 4 | 1 | `98ce69e1-fe60-4b11-b3e3-68d1da1850d5` |

Not confirmed yet: 2027-01-11 (Monday) would be Week 4 Session 2
(`98685a7a-683a-423f-8e21-5ce720b929fa`) if the same pattern continues. It is not in the map
until Amit confirms it.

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
6. Download the combined file for the members lesson, and the two separate Zoom files for
   public edits. The face must come from Zoom's **active speaker** file (`speaker.mp4`). The
   shared screen must come from Zoom's **shared screen** file (`screen.mp4`). Do not download
   only the one combined mp4 for public videos. Never upscale the combined file for a public
   face crop.
   Combined members file: `curl -L -o /home/user/zoom/aws/raw/<DATE>.mp4 "<playUrl>"`.
   Several parts of one meeting:
   ```bash
   ffmpeg -f concat -safe 0 -i list.txt -c copy /home/user/zoom/aws/raw/<DATE>.mp4
   ```
   Separate files, from `recordings_list` `recording_files` (`download_url`, not `play_url`):
   ```bash
   curl -L --fail -o /home/user/zoom/aws/raw/<DATE>-speaker.mp4 "<active_speaker download_url>"
   curl -L --fail -o /home/user/zoom/aws/raw/<DATE>-screen.mp4 "<shared_screen download_url>"
   ```
   Copy those two files to the public edit names as well:
   ```bash
   mkdir -p /home/user/zoom/aws/<DATE>
   cp /home/user/zoom/aws/raw/<DATE>-speaker.mp4 /home/user/zoom/aws/<DATE>/speaker.mp4
   cp /home/user/zoom/aws/raw/<DATE>-screen.mp4 /home/user/zoom/aws/<DATE>/screen.mp4
   ```
   If either separate file is missing, stop public renders and report `speaker or screen file missing`.
   Do not upscale the combined file as a substitute.
7. Audio: `ffmpeg -i /home/user/zoom/aws/raw/<DATE>.mp4 -ac 1 -ar 16000 /home/user/zoom/aws/raw/<DATE>.wav`.

```bash
export SESSION_SRC=/home/user/zoom/aws/raw/<DATE>.mp4
export SESSION_FACE=/home/user/zoom/aws/raw/<DATE>-speaker.mp4
export SESSION_SCREEN=/home/user/zoom/aws/raw/<DATE>-screen.mp4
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

One entry in `parts` is one chapter of the full video, in the order he taught it, from lead
generation through the automated webinar topics he actually covered. Do not invent a topic he
did not teach. Skip the waiting room, "can you hear me" loops, and a trailing goodbye that has
no teaching. Keep real Q&A that teaches.

Aim for 8 to 15 chapters in that one video. A chapter can hold more than one small idea when
they are one result. Do not split a topic to make a short clip. These entries are chapters
inside the full video. They are not separate files to upload. Silence removal and the `drop`
list stay as they are: long pauses and mistakes come out, stories and real questions stay.
Hard cap: the joined full video under 95 MB.

Title card top line (on the full video, at each chapter), digits, no leading zero:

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

The real `parts` array has 8 to 15 objects. The block above shows the shape of one.

`card` may also be passed as `--card` with the same text. The flag wins if both are set. With
neither, the script falls back to the Mastermind line, which is wrong for this job. Set `card`.

## 5. Render

`members/make_full.py` joins the chapters into one video. It still cuts silences and the
`drop` ranges, and it still puts the title card on each chapter. Do not pass `--clips`. Do not
render, keep, or upload a topic part file.

```bash
python3 members/make_full.py sessions-aws/<DATE>/parts.json \
  --src "$SESSION_SRC" --wav "$SESSION_WAV" \
  --out "$SESSION_OUT" \
  --max-mb 95
```

That writes:

- `$SESSION_OUT/full.mp4`, the one full edited class, under 95 MB, with a 4 second title card
  at each chapter and `chapters.txt` timestamps.
- `$SESSION_OUT/full.json` with the chapter lines.

Re-running resumes. Finished files are kept. To recut one chapter after you fix a `drop` range,
delete that chapter file under `$SESSION_OUT/_chapters/` and delete `$SESSION_OUT/full.mp4`,
then run the same command again.

QA, and look at the frames (do not only trust the log):

```bash
ffmpeg -y -ss 1.5 -i "$SESSION_OUT/full.mp4" -frames:v 1 /tmp/aws-card.png
ffmpeg -y -ss 30 -i "$SESSION_OUT/full.mp4" -frames:v 1 /tmp/aws-body.png
ffprobe -v error -show_entries format=duration,size -of default=nw=1 "$SESSION_OUT/full.mp4"
```

The card frame must read `AUTOMATED WEBINAR SYSTEM | WEEK <week> | SESSION <session>` plus the
chapter title. Body text on a shared screen must be readable. `full.mp4` must be under 95 MB.
`chapters.txt` must have 8 to 15 lines. If it does not, fix `parts.json` and recut. The script
exits if the file is over the vault limit.

### Transcript of the edited video

Section 3 times the raw recording so you can choose the cuts. Chapter times and the notes must
match the edited video, which is shorter. After `full.mp4` passes QA, transcribe that file
with local faster-whisper (same tool as section 3). Run the `cd` from the repo root:

```bash
ffmpeg -y -i "$SESSION_OUT/full.mp4" -ac 1 -ar 16000 "$SESSION_OUT/full.wav"
cd studio && tools/transcribe_full.sh "$SESSION_OUT/full.wav" "$SESSION_OUT/transcript"
```

Use this transcript, the title cards, and `chapters.txt` to write the chapter list and the
notes. Timestamps are the edited clock in `chapters.txt` (`00:00 Title` or `1:10:06 Title`,
not the raw recording clock). Titles are short simple English, taken from the topic title card
or from what he says at that moment in this transcript. If a title card and the transcript
disagree, fix `parts.json` and recut that chapter before you publish. Leave this transcript in
the work dir. Do not commit it.

## 6. Words on the lessons

Simple English. Russell Brunson: you, the result, a short sentence, a next step. No em dash,
no en dash. Never the word Free. If he used it, rephrase the line without it. Do not claim a
result is guaranteed, or that it happens in every case, and do not write a 100 percent claim.
The same rules apply to the notes PDF. Put every title, both descriptions, and the
PDF body into `/tmp/lesson.txt` and scan before upload:

```bash
python3 -c "import pathlib,sys; t=pathlib.Path(sys.argv[1]).read_text(); assert '\u2014' not in t and '\u2013' not in t and 'Free' not in t and 'free' not in t" /tmp/lesson.txt
```

**Full lesson title** (exact shape): `Week <week> Session <session> | Full Session`
Example: `Week 1 Session 1 | Full Session`

**Full lesson description.** A 1 to 2 line intro, then the chapter list, then "In one minute",
then any bonus links he named, then one line that points at the notes lesson. 8 to 15 chapter
lines. Each line is `00:00 Title` or `1:10:06 Title` (hour included only when there is one,
no leading zero on the hour). Titles are short simple English from the title card or the
edited transcript. Times come from `chapters.txt`.

```
Week <week>, Session <session> of the Automated Webinar System. This is the full class, with the long pauses and the false starts cut out.

00:00 The Lead That Starts Your Webinar
12:40 <next short title>
1:10:06 <later title>

In one minute:
<two or three short sentences: what Amit taught, and the one thing to do before the next class>

Bonuses from this session:
- <bonus name>: <https url>
- <bonus name>: link needed

Your notes and action steps are in the next lesson: Week <week> Session <session>: Notes and Action Steps.
```

If he named no bonus, leave the bonuses block out. Do not invent one.

**Notes lesson title** (exact shape): `Week <week> Session <session>: Notes and Action Steps`
Example: `Week 1 Session 1: Notes and Action Steps`

This is a PDF lesson. Publish it. It sits immediately after the full video lesson.

**Notes lesson description** (one line): `Key points, homework, and what comes next for Week <week> Session <session>.`

**Notes PDF.** 1 to 2 pages, simple English, for that session only. Build it at
`$SESSION_OUT/notes.pdf` with local Python (`pip install reportlab` if it is missing). No paid
API. Navy `#0B1F3A` for the title, the headings, and the rules. Green `#1F7A4D` for the
checklist marks and the "What comes next" heading. White page. Body text `#1A1A1A`.

Write the body in this order:

1. Title: `Week <week> Session <session>: Notes and Action Steps`, plus the session date.
2. Key points. One block per chapter. Start each block with that chapter's edited time and
   title (`00:00 Title`). Under it, one or two short sentences from the edited transcript.
   Only what he taught.
3. Homework. A checklist of the actions he told them to do before the next class. If he gave
   no separate assignment, use the one next step from "In one minute". Do not invent tasks,
   numbers, or links.
4. What comes next. The next live class from `program.json` (date, week, session; skip rows
   with `"status": "cancelled"`), plus
   anything he said to watch or do before it. If this date is the last one in the map, say
   this was the last scheduled class. Do not invent another date.

Open the PDF and read it. It must be 1 or 2 pages. The vault cap for a PDF is 25 MB. If the
draft is long, cut each chapter to one sentence until it fits. Do not drop a chapter time.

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
first, then the notes PDF, and stop. Do not upload a topic part. If the section already has a
lesson whose title contains `| Part `, leave it, do not upload another one, and add a problem
line: `old part lesson still in module: <title>`.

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

1. `get_vault_upload_url` with a file name such as `aws-<DATE>-full.mp4` or `aws-<DATE>-notes.pdf`.
   The PDF goes to the Vault before its lesson is created.
2. PUT the file. Video: `curl -X PUT -H 'Content-Type: video/mp4' --data-binary @<file> "<upload_url>"`.
   PDF: `curl -X PUT -H 'Content-Type: application/pdf' --data-binary @<file> "<upload_url>"`.
   Wait for 200. Run it in the foreground. If the call ends in Bad Gateway, `query_vault_files`
   for that file name before you request another upload URL.
3. `create_vault_file` (preview, then `confirm: true` with the `preview_token`). Keep the
   `vault_file_id`.
4. `community_add_lesson`: `course` = the course id, `section` = the module id,
   `vault_file_id` = the id you just stored, `published` = true, `title` and `description`
   from section 6. Full video: `type` = `upload_video`. Notes PDF: `type` = `pdf`.
   Preview, then `confirm: true` with the `preview_token`.
   This publish step is pre-approved for lessons this runbook creates.
5. Write the vault id and lesson id into the ledger immediately. Commit and push
   `sessions-aws/<DATE>/ledger.json` before you start the next file. A crash then cannot
   create a duplicate on the next run.

Do not call `community_add_lesson` for the Weekly Mastermind Session course
(`91ccf984-1c63-5611-bdbb-f49a2e956143`).

## 8. Public YouTube long videos, YouTube Shorts, and Instagram Reels

Do this for EVERY AWS session, including W1S1 on 14 Dec 2026, W1S2 on 18 Dec 2026, and all
future AWS sessions. Members lessons do not replace this section. A run that published the
course lessons and skipped public videos is not complete.

Accounts: YouTube "Digital Amit" `UCzWIvT8Vzrs0uUVVL5Clbtw`, Instagram digital.amit1
`28789774603967005`.

Schedule times, Asia/Kolkata:
- YouTube long videos: 8:00 PM IST
- YouTube Shorts: 10:00 AM IST
- Instagram Reels: 10:00 AM IST (same clock as the matching Short)

Check `pub/ledger.json` before you schedule anything. Never schedule the same video twice.
Also compare against the live Content Tracker Google Sheet
`1-sjV-41-NXullEQXyqphz9gYwNGDtiaRa9o4Cmize7g` (Queue and Published tabs). If that sheet is
unavailable, read the YouTube channel and Instagram account directly to identify existing
videos and occupied slots. Videos may have been uploaded manually and may be missing from this
ledger. If neither the Content Tracker nor both publishing accounts can be checked, do not
upload public videos; finish the members lessons and report the blocker.
Earlier AWS sessions include W1S1 (2026-12-14), W1S2 (2026-12-18), W2S1 (2026-12-21), and
W2S2 (2026-12-28). For each earlier AWS session, produce and schedule only the public video
types that are still missing, from the saved recording or from a fresh download of that date.

### Quality and publishing rules (Amit, 19 Dec 2026)

1. **Master brief.** Follow `SESSION-EDITING-MASTER-BRIEF.md` v1.0 for every public cut.
2. **Separate Zoom files.** Use both separate Zoom files: `speaker.mp4` for the face and
   `screen.mp4` for the screen. Never upscale the combined file. No circular face bubble.
3. **Pro Studio zero-blur HQ editing.** Level 3 cuts for long videos. Centered zero-blur
   1080x1920 vertical layout for Shorts and Reels. The face must stay sharp. Do not crop the
   combined-file tile and scale it up.
4. **Loudness.** Master every public file to `-14.0 LUFS` (+/- 1 LUFS). True peak at or below
   `-1.0 dBTP`. Measure with ffmpeg `loudnorm` or `ebur128` and fix any file that misses.
5. **Mandatory custom art.** Every YouTube long video needs a custom thumbnail (16:9). Every
   YouTube Short and every Instagram Reel needs a cover (9:16). Generate them in ChatGPT from
   Amit's photos in `/workspace/shared-assets/amit-photos`. Never use blurry video frames.
   Never use Claude-made images.
6. **vidIQ SEO research first.** Before you write titles, descriptions, or tags, run vidIQ
   SEO research. Write trend-aligned and problem-aligned English titles, descriptions, and
   tags. Zero em dash or en dash characters in any of that copy.
7. **Strict privacy audit.** Zero phone numbers, emails, private keys, or participant PII in
   the video, audio, on-screen text, title, description, tags, caption, thumbnail, or cover.
   Public videos contain only Amit's own voice and face. Any privacy breach is an automatic
   fail. Do not upload or schedule a failed item.
8. **YouTube Studio, not vidIQ publish.** Upload and schedule YouTube long videos and YouTube
   Shorts directly through YouTube Studio in the signed-in box browser. Never through vidIQ
   publish, which triggers `youtube_mfa` verification prompts. Use vidIQ for SEO research and
   channel reads only. Instagram Reels continue to be scheduled via vidIQ or Instagram directly.

9. **Performance first.** Before every new video edit, thumbnail, or SEO batch, analyze the
   published videos' Views and Likes in the Content Tracker Performance tab and apply winning
   patterns for topics, thumbnails, titles, headlines, descriptions, and SEO.
10. **Final publishing check.** Before every video, Short, or Reel is published or scheduled,
    and again before a scheduled item goes live whenever a check is possible, verify its
    headline, title, description, thumbnail or cover, tags, video, and privacy. A privacy breach
    is an automatic fail.
11. **Content Tracker.** Log every YouTube long video, YouTube Short, and Instagram Reel with
    the full 20-column SEO and quality checklist in the Content Tracker Google Sheet
    `1-sjV-41-NXullEQXyqphz9gYwNGDtiaRa9o4Cmize7g` and the Content Dashboard Page
    `a77e5ff1-94cb-488e-8ca4-7f1bf6699005` (slot `contentTracker`). If either cannot be
    updated, report the unlogged items so the team can add them.

### Steps

1. Plan the public cuts from the edited-session transcript. Public videos are for people who
   are not yet customers. Skip waiting-room talk, member faces, member voices, and members-only
   references. Each Short or Reel is one idea with a hook in the first 1 to 3 seconds. Each
   long video is one clear topic.
2. Render with Pro Studio. Point the face at `speaker.mp4` and the screen at `screen.mp4`.
   Long videos: Level 3 cuts, 16:9. Shorts and Reels: centered zero-blur 1080x1920. No circular
   face bubble. QA frames: full face in frame, readable screen text, no participant PII.
3. Master loudness to `-14.0 LUFS` (+/- 1 LUFS) and true peak at or below `-1.0 dBTP`.
4. Run vidIQ SEO research. Write the English title, description, and tags. Scan every string
   and confirm there is no em dash and no en dash.
5. Generate the 16:9 thumbnail and the 9:16 covers in ChatGPT from
   `/workspace/shared-assets/amit-photos`. Check each image at small size. A missing or blurry
   thumbnail or cover means the item is not finished.
6. Run the privacy audit on the rendered file, the copy, and the art. Any phone number, email,
   private key, or participant PII is an automatic fail. Recut or rewrite, then audit again.
7. Pick free slots. Long videos at 8:00 PM IST. Shorts and matching Reels at 10:00 AM IST.
   Do not use the 18:00 IST Short slot or the 13:00 IST long slot for AWS public videos.
   You may run `python3 pub/schedule.py --type long --count <longs>` and
   `python3 pub/schedule.py --type short --count <shorts>` to find free days, then keep only
   the 8:00 PM IST long slots and the 10:00 AM IST Short slots.
8. Upload and schedule each YouTube long video and each YouTube Short in YouTube Studio in
   the signed-in box browser. Attach the custom thumbnail or Short cover. Set the title,
   description, and tags from step 4. Schedule long videos at 8:00 PM IST and Shorts at
   10:00 AM IST. Confirm the item shows as scheduled in YouTube Studio. Do not call
   `vidiq_social_post_draft_create` or `vidiq_social_post_publish` for YouTube.
9. Schedule the matching Instagram Reel at 10:00 AM IST via vidIQ or Instagram directly. Set
   the 9:16 cover as the Reel cover. Do not schedule a Reel without that cover.
10. Record every public item in `pub/ledger.json` with
    `python3 pub/schedule.py record items.json`, including the cover object. Then run
    `python3 pub/schedule.py check items.json`. A missing cover means the run is not complete.

If YouTube Studio is not signed in, stop the YouTube uploads, finish Instagram if you can,
and put `YouTube Studio not signed in` at the top of the report.

## 9. Ledger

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
      "role": "notes",
      "title": "Week 1 Session 1: Notes and Action Steps",
      "vault_file_id": "",
      "lesson_id": "",
      "file": "notes.pdf",
      "pages": 2
    }
  ],
  "public": [
    {
      "id": "aws-2026-12-14/long01",
      "type": "long",
      "publishAt": "2026-12-20T20:00:00+05:30",
      "youtube": {"videoId": "", "studio": "scheduled"},
      "cover": {"file": "", "youtubeImageId": "", "status": "attached"}
    },
    {
      "id": "aws-2026-12-14/short01",
      "type": "short",
      "publishAt": "2026-12-20T10:00:00+05:30",
      "youtube": {"videoId": "", "studio": "scheduled"},
      "instagram": {"postId": ""},
      "cover": {"file": "", "youtubeImageId": "", "instagramCoverId": "", "status": "attached"}
    }
  ],
  "problems": []
}
```

`status` is `published` when every lesson has a lesson id and every required public YouTube
long video, YouTube Short, and Instagram Reel is scheduled, `partial` when some of those are
done, `blocked` when none could be uploaded or scheduled. `problems` is a list of short
strings. An empty list means a clean run. A bonus with `link needed` is also a problem line:
`Bonus needs a link: <name>`. A missing public video, thumbnail, or cover is a problem line.

## 10. Report and push

Write `sessions-aws/<DATE>/report.md`:

```markdown
# Automated Webinar System | <D Mon YYYY> | Week <w> Session <s>

## 9 AM announcement
<one line headline>

## Lessons
- Week <w> Session <s> | Full Session | lesson <id> | vault <id>
- Week <w> Session <s>: Notes and Action Steps | lesson <id> | vault <id>

## Public videos
- YouTube long | <title> | 8:00 PM IST | <date> | <studio link or video id> | thumbnail attached
- YouTube Short | <title> | 10:00 AM IST | <date> | <studio link or video id> | cover attached
- Instagram Reel | <title> | 10:00 AM IST | <date> | <link or post id> | cover attached

## Topics
- 00:00 <chapter title>
- 12:40 <chapter title>

## Bonuses
- <name>: <url or link needed>

## Problems
- None
```

The Topics lines are the chapter titles with their times on the edited video, so the 9 AM note
can name the session in a single line and still list what was inside. There are 8 to 15 lines.

Commit and push, same finish as the Mastermind job. Add only:

- `sessions-aws/<DATE>/parts.json`
- `sessions-aws/<DATE>/ledger.json`
- `sessions-aws/<DATE>/report.md`
- `sessions-aws/program.json` if you extended the map
- `pub/ledger.json` after public items are recorded

Never add mp4, wav, pdf, thumbnails, covers, or the transcript. Do not claim a lesson is
published unless you have the lesson id from `community_add_lesson`. Do not claim a public
video is scheduled unless you verified it in YouTube Studio, vidIQ, or Instagram. A missing
thumbnail or cover means the run is not complete.
