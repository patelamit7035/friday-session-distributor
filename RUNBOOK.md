# Weekly run: Friday Mastermind to members course, YouTube and Instagram

This is the job a scheduled cloud session runs every **Saturday 01:30 IST**, after Amit Patel's
Friday Mastermind on Zoom. The session runs alone. Amit does not review drafts, and he has given
a standing approval to publish and schedule everything this runbook produces, under the rules
below. Do every step; when a step is blocked, finish the rest and report the blocker at the end.

**Automated Webinar System pause (14 Dec 2026 through 8 Jan 2027).** On those Fridays the Zoom
at 7:30 PM IST is the Automated Webinar System webinar, not the Mastermind. The Mastermind is
paused. If the Friday recording is that webinar, stop this job and report
"No Mastermind session this week". Hard rule 9 below. The other job is
[RUNBOOK-AWS.md](RUNBOOK-AWS.md).

Work dir: `/home/user/zoom/<DATE>/` where DATE is the Friday's date (YYYY-MM-DD).
Repo: this checkout (`friday-session-distributor`). Commit and push the ledger and the session
folder at the end.

## Hard rules (never break)

1. **Free tools only.** No ElevenLabs or any paid generation API. Local faster-whisper, ffmpeg,
   Remotion only.
2. **Public content (YouTube, Instagram) is for people who are not yet customers.** It contains
   only Amit's own voice and face. Never a member's face, voice, name, business, numbers, or a
   chat panel with names. Shared screens that show a member's build: face or graphic layout only.
   Cut members-only references ("next Friday", "group mein recording").
3. **Members version (FunnelOS course)** is the full session as ONE video with chapter timestamps
   (never several part videos), so members appear there. It goes only into the course. Never share its vault links anywhere else.
4. Never put a number or claim on screen that Amit did not clearly say. No income claims.
5. Roman Hinglish on screen. No Devanagari. Never the em dash or en dash characters anywhere
   (titles, descriptions, captions, code comments you write).
6. Never schedule the same video twice: every item goes into `pub/ledger.json`, and you check
   the ledger before publishing.
7. **Cover and thumbnail are mandatory. A post without one is not finished.**
   - Every YouTube Short must have a designed cover, attached as the YouTube custom thumbnail
     at upload or draft time.
   - The matching Instagram Reel must use that same designed cover, set as the Reel cover at
     upload or draft time. Never schedule a Reel and hope the first video frame will do.
   - Every YouTube long video must have a custom thumbnail, attached at upload or draft time.
   - Quality: designer quality, viral style, not a basic or text-only card. Curiosity gap, so
     people feel they must watch. Visual first, text second. One person (Amit) with a clear
     emotion, plus a visual of the result or dream the video delivers, so the thumbnail alone
     shows what is inside. Short punchy text, max about 4 words, Roman Hinglish or English.
   - Long thumbnail size: 1280x720 (16:9), JPG under 2 MB. Short and Reel cover size: 1080x1920
     (9:16), with all key content (face, result visual, text) inside the center 1080x1350 safe
     area so the Instagram grid crop still reads.
   - The Remotion still (spec `thumbnail` / `cover`) can be a starting frame. It is not enough
     on its own if it is a text card or a plain face frame. Build a designer still that meets
     the rules above. If an image model is available in this environment, use it with a
     reference photo of Amit. If not, compose the still locally (ffmpeg or Remotion) so it still
     has Amit, a result visual, and short text. Do not break rule 1 to do this.
   - If any Short, Reel, or long video is missing its cover or thumbnail, flag it in the final
     report and in `pub/ledger.json` (`cover.status: "missing"`). Run
     `python3 pub/schedule.py check` on the items you just recorded. A missing cover means the
     run is not complete. Do not claim the week is done.
8. **No circular face bubble (Amit, 14 Dec 2026).** Long videos, Shorts and Reels must not show
   Amit's face inside a circle. The webcam tile is small, and a circle crop often showed only his
   teeth or only his eyes. The engine does not draw that bubble: not on the `graphic` layout
   (reels and longs), not on the reel `screen` layout, not on the reel CTA card, and not on the
   long    end screen. Face layout, split layout, and the rounded-square face insets on long `screen`
   and `split` stay, because those show the full face. QA: look at frames from a graphic part, a
   reel screen part, the CTA card, and the end screen. Any circle with his face means re-render.
9. **Automated Webinar System guard (Amit, 14 Dec 2026).** Webinar id `91261012278`
   (written `912 6101 2278`; ignore spaces and hyphens). Topic
   `Automated Webinar System - 4 Week Live Challenge`. A recording matches when its meeting
   id normalizes to `91261012278`, or when its Zoom topic contains `Automated Webinar System`.
   Skip every matching recording completely. Do not download it for this job, do not upload it
   to the Weekly Mastermind Session course, do not cut Reels or long videos from it, and do not
   schedule it on YouTube or Instagram. The Tuesday and Saturday job in
   [RUNBOOK-AWS.md](RUNBOOK-AWS.md) handles that recording.
   If the only Friday recording is that webinar, stop and report exactly:
   `No Mastermind session this week`.
   If a real Friday Mastermind recording is also there (different id and a topic that does not
   contain Automated Webinar System), run this job on that recording only.

## 0. Setup

```bash
cd studio && npm ci && cd ..          # Remotion engine
pip install faster-whisper numpy      # if missing
bash studio/tools/gen_sfx.sh          # only if studio/public/sfx is empty
```
Network hosts needed: ssrweb.zoom.us (recording download), huggingface.co and its CDN hosts
(Whisper model), myappzbackend.com (FunnelOS vault upload), studio.youtube.com and youtube.com
(YouTube Studio upload and schedule), mcp.vidiq.com and storage.googleapis.com (vidIQ SEO
research, channel reads, and Instagram Reels). If one is refused, request it through the
environment tools and continue with other steps meanwhile.

## 1. Fetch the recording (Zoom_for_Claude connector)

The face in Shorts, Reels and long videos must come from Zoom's **active speaker** file, and
the shared screen from Zoom's **shared screen** file. Do not download only the one combined
mp4. That combined file (`shared_screen_with_speaker_view`) is a layout: the screen on the
left and Amit in a 320x180 tile. Cropping that tile and scaling it up is why the face looks
soft. The separate files are already turned on for this account.

What the connector and the Zoom recording API return (checked on the 4 Dec 2026 and
11 Dec 2026 Mastermind recordings):

- `recordings_list` returns the meeting with a `recording_files` array (the connector may
  use camelCase: `recordingFiles`). Each file has `recording_type`, `file_type`, `file_size`,
  `recording_start`, `recording_end`, `download_url`, and `play_url`.
- Video `recording_type` values on this account:
  - `active_speaker`: the face. Native size measured at **640x360** (twice the old tile, not
    1080p). Use this file as-is. If Zoom later writes a larger speaker file, the engine uses
    that native size too.
  - `shared_screen`: the screen only. Measured at **1470x956**, the same pixels as the old
    screen crop. Screen rects in specs stay in this pixel space.
  - `shared_screen_with_speaker_view`: the combined layout (1790x956 on 4 Dec). This is the
    members video and the reference clock for word timings. It is the fallback face source
    only when the two files above are missing.
  - `gallery_view` is not the face. Do not use it for Amit's close-up. It was not present on
    those two Fridays.
- A meeting can contain a short extra clip plus the real session (11 Dec has a 34 second clip
  at 14:00 UTC and the session at 14:05). Pick the **longest** file of each type. The short
  clip does not overlap the session.
- `download_url` is the file. `curl -L` follows it to `ssrweb.zoom.us` and the body is an mp4.
  The list `play_url` is an HTML player page, not the video. `get_recording_resource` with
  `types=playUrl` returns one signed URL for the combined view. Do not use that single URL
  as the speaker file or the screen file.
- `recording_start` can differ by a second or two between files. The engine aligns them.
  The combined file is the reference clock, because the WAV and the word timings come from it.
  `file_time = reference_time - offset`, and `offset = file recording_start - combined recording_start`.

Steps:

1. `recordings_list` for the last 2 days. Apply hard rule 9 first. Drop every recording whose
   meeting id is `91261012278` or whose topic contains `Automated Webinar System`. Do not pick
   "the longest Friday" until those are gone: during the 4 week challenge the longest Friday
   file is the webinar, and it must not enter this job.
2. From what remains, pick the Friday Mastermind meeting of DATE (longest recording on that
   Friday, usually about 3 hours).
   - If the list had an Automated Webinar System recording and nothing remains, stop and report
     exactly `No Mastermind session this week`. Do not continue to FunnelOS or to public posts.
   - If Friday has no recording at all, stop and report "no session this week".
3. Save that one meeting object (with `recording_files`) to `/tmp/meeting.json`. It contains
   download URLs. Do not commit it.
4. Pick the files and write a manifest with no URLs:
   ```bash
   python3 studio/tools/zoom_sources.py /tmp/meeting.json --date <DATE> \
     --raw-dir /home/user/zoom/raw --plan > /tmp/zoom-plan.json
   ```
   The manifest is `/home/user/zoom/raw/<DATE>.sources.json`. `--plan` prints each role's
   `downloadUrl` (`combined`, `face`, `screen`), path, `recording_type`, and `offsetSec`.
5. Download each URL in the plan. If curl returns AccessDenied or 401, call `recordings_list`
   again (the URL expired) and repeat steps 3 to 5. Do not reuse one playUrl for every role.
   ```bash
   curl -L --fail -o /home/user/zoom/raw/<DATE>.mp4 "<combined downloadUrl>"
   curl -L --fail -o /home/user/zoom/raw/<DATE>-speaker.mp4 "<face downloadUrl>"
   curl -L --fail -o /home/user/zoom/raw/<DATE>-screen.mp4 "<screen downloadUrl>"
   ```
6. If the manifest `mode` is `combined-fallback` (no `active_speaker` or no `shared_screen`),
   download the combined file only. The warning in the manifest must be copied into the job
   report. `make.py` repeats it. Public videos then use the old tile crop.
7. Audio from the **combined** file, so captions stay on that clock:
   `ffmpeg -i raw/<DATE>.mp4 -ac 1 -ar 16000 raw/<DATE>.wav`.
   `get_recording_resource` with `types=transcript` is still only a topic finder. Word timings
   come from the local Whisper pass in step 2.

Set for every later command:
```bash
export SESSION_SRC=/home/user/zoom/raw/<DATE>.mp4
export SESSION_FACE=/home/user/zoom/raw/<DATE>-speaker.mp4
export SESSION_SCREEN=/home/user/zoom/raw/<DATE>-screen.mp4
export SESSION_SOURCES=/home/user/zoom/raw/<DATE>.sources.json
export SESSION_WAV=/home/user/zoom/raw/<DATE>.wav
export SESSION_OUT=/home/user/zoom/<DATE>/output
```

`SESSION_FACE_OFFSET` and `SESSION_SCREEN_OFFSET` override the manifest (seconds;
`file_time = reference_time - offset`). Leave them unset and let `make.py` read
`offsetSec`, then refine it with a short audio cross-correlation against `SESSION_WAV`.
`SESSION_SRC` is still the members video (`members/make_full.py`). Do not point that at the
speaker file.

## 2. Transcript

Zoom's transcript is good for finding topics but garbled for exact words. For word timings run
(about 3x realtime, 20-minute chunks so memory stays safe):
```bash
cd studio && tools/transcribe_full.sh $SESSION_WAV /home/user/zoom/<DATE>/transcript
```

## 3. Members version to FunnelOS course: ONE video (do this first, it is the members' promise)

**Rule from Amit: the FunnelOS course gets exactly ONE video per Friday session. Never upload
several parts (no "Part 1, Part 2" lessons).** Topics become chapters inside that one video and a
timestamp list in the lesson description, like YouTube chapters. (Reels and long videos for
YouTube/Instagram are still many separate videos; this rule is only for FunnelOS.)

1. From the transcript, split the session into topics (usually 8 to 12): skip the waiting-room
   start, cut where the topic changes. Write `sessions/<DATE>/parts.json` (see
   `sessions/2026-12-04/parts.json` for the format; `label` like "11 DEC 2026"; Roman Hinglish
   titles such as "Live Case: ..." or "Q&A + ..."). These are chapters, not separate uploads.
2. `python3 members/make_full.py sessions/<DATE>/parts.json --src $SESSION_SRC --wav $SESSION_WAV --out /home/user/zoom/<DATE>/members_full`
   It shortens long silences, puts a 4 s "TOPIC N" title card at the start of each chapter,
   joins everything into `full.mp4` sized under 95 MB (vault limit is 100 MB per video; it
   lowers the bitrate to fit, 1280 wide, 10 fps) and writes `chapters.txt` with the timestamps.
   Re-running resumes. About 1 to 2 hours for a 3-hour session.
3. QA: look at a few frames (`ffmpeg -ss <t> -frames:v 1`), including one title card and one
   shared screen: text on screen must be readable. Check `full.mp4` is under 100 MB.
4. FunnelOS connector: `get_vault_upload_url` then
   `curl -X PUT -H 'Content-Type: video/mp4' --data-binary @full.mp4 "<upload_url>"`
   (wait for 200; run it in the foreground, never `... | grep` after `wait`), then
   `create_vault_file` (preview, then `confirm:true` with the `preview_token`).
   If a call ends in "Bad Gateway", check with `query_vault_files` before repeating it.
5. Course **"Weekly Mastermind Session"** (id `91ccf984-1c63-5611-bdbb-f49a2e956143`). Use the
   section for the month (December = `9b3b3895-da60-4194-940e-be1e07f6ac86`). For a new month,
   create a section named after the month with `community_add_course_section`.
6. ONE `community_add_lesson`: type `upload_video`, `published: true`,
   title `"<D Mon> | <what this session was about>"`: never just "Friday Mastermind" (every
   session is one). Name the main theme and the biggest things covered, from the chapters,
   in Roman Hinglish, about 60 to 90 characters. Example for 4 Dec 2026:
   `"4 Dec | FunnelOS + Claude AI Business Automation: 5 Live Cases + Automated Meta Ads"`.
   Description:
   ```
   Friday Mastermind, <D Mon YYYY>. Is session mein kya cover hua (time pe click/seek karein):

   <contents of chapters.txt, one "MM:SS Title" line per topic>
   ```
   Before adding, check the section has no lesson for this date yet (never add it twice).
   Note: `community_archive_course_item` does NOT hide a lesson from the members' player
   (community.funnelos.in). To take a lesson away from members, set it to draft
   (`community_update_course_item` with `published: false`).

## 4. Public content: plan

Read `docs/EDITING-RULES.md` (production brief) and `studio/README.md` (engine + spec format).
From the transcript pick:
- **Reels/Shorts: at least 8**, 30 to 60 s, each one idea with a strong hook in the first 1 to 3 s.
- **YouTube long videos: at least 3**, about 5 min (3.5 to 6), each one clear topic.
Audience: Indian coaches, consultants, course creators, small business owners who are not yet
customers. Note every range where the shared screen or a voice belongs to a member, and avoid it.

## 5. Edit and render

- One JSON spec per video in `studio/specs/` (copy patterns from the 2026-12-04 specs).
- Reels: new visual about every 1 s, word-by-word captions, CTA "Comment '<KEYWORD>' karo".
- Long: visual every 2 to 4 s, no silent parts, chapter cards, coming-up montage, lower third,
  end screen; CTA subscribe + "Free webinar ka link description mein".
- Render one at a time: `flock /tmp/studio-render.lock python3 make.py specs/<id>.json --concurrency 3`.
- QA: extract frames (`tools/qa_frames.py`) and look at them: captions in sync, nothing cut off,
  no member on screen, no circular face bubble (hard rule 8: graphic, reel screen, CTA, end screen).
  **Face must be sharp, and the full face must be in frame.** On a face layout and on a split
  layout, you can see forehead, eyes, and chin, not a soft blow-up of the corner tile and not
  a crop that cuts the head. If `make.py` logged a separate-file fallback, the face will be
  soft: that warning belongs at the top of the job report, and this QA item fails until a
  real speaker file is used or you explicitly report the fallback. Covers and thumbnails must be checked at
  small size against rule 7 (face emotion, result visual, short text, safe area). Fix and re-render.
- Outputs: `$SESSION_OUT/reels/`, `$SESSION_OUT/youtube/`, `$SESSION_OUT/thumbnails/` (a
  designer cover or thumbnail for every item, not a basic text card; long videos also need a
  JPG under 2 MB), `$SESSION_OUT/meta/<id>.json` with title, description (long: chapters from
  the final edit), tags, ig_caption (reels), duration_sec, and `thumbnail` path. Follow hard
  rule 7 for design, size, and the Instagram 1080x1350 safe area.
- Webinar link everywhere: **https://workshop.onemanbusiness.in/**. In Instagram captions also
  add the line `Ya seedha link: workshop.onemanbusiness.in (bio mein bhi hai)`.

## 6. Schedule (YouTube Studio for YouTube, vidIQ or Instagram for Reels)

Accounts: YouTube "Digital Amit" `UCzWIvT8Vzrs0uUVVL5Clbtw`, Instagram digital.amit1
`28789774603967005`. For Instagram Reels through vidIQ, check `vidiq_social_account_list`:
Instagram must have `canPublish: true`.

vidIQ is used only for SEO research, channel reads, and Instagram Reels scheduling.
Upload and schedule every YouTube long video and every YouTube Short directly through
YouTube Studio in the signed-in box browser. Never create a YouTube draft and never publish
YouTube through vidIQ. vidIQ YouTube publish triggers `youtube_mfa` verification prompts.

1. SEO research first with vidIQ. Write trend-aligned and problem-aligned English titles,
   descriptions, and tags. Zero em dash or en dash characters. Then pick slots:
   `python3 pub/schedule.py --type short --count <reels>` and
   `python3 pub/schedule.py --type long --count <longs>`. This applies the rule: daily including
   Saturday, continue after the last scheduled day, 1 per day until 30 days ahead are covered,
   then a 2nd slot per day from the nearest day. Primary times: YouTube Shorts at 10:00 AM IST,
   YouTube long videos at 8:00 PM IST. The second slots stay Shorts 18:00 IST and long
   13:00 IST. Instagram Reels go at the same time as their Short.
2. Open YouTube Studio in the signed-in box browser. Upload each YouTube long video and each
   YouTube Short from the rendered files. Set the title, description, and tags from step 1.
   Attach the custom thumbnail on every long video and the custom cover on every Short.
   Schedule long videos at 8:00 PM IST and Shorts at 10:00 AM IST on the slot from step 1
   (or the second slot when the picker assigned that). Confirm each item shows as scheduled
   in YouTube Studio and record the YouTube video id. Do not call `vidiq_video_upload`,
   `vidiq_social_post_draft_create`, or `vidiq_social_post_publish` for YouTube.
3. Schedule the matching Instagram Reel at the same time as its Short, through vidIQ or
   Instagram directly. For vidIQ: upload the video with `vidiq_video_upload` and
   `bash pub/vidiq_put.sh`, upload the cover with `vidiq_upload_image`, then create and
   publish an Instagram-only draft with `vidiq_social_post_draft_create` and
   `vidiq_social_post_publish`. Set the designed cover as the Reel cover at draft or upload
   time. Do not publish or schedule a Reel without that cover. This Instagram publish is
   pre-approved by Amit for content made by this runbook.
   If Instagram has `canPublish: false`, call `vidiq_social_account_connect` and put that link
   in the report, or schedule the Reel in Instagram directly.
4. Check YouTube Studio until each long video and each Short is scheduled. Check
   `vidiq_social_post_status` or Instagram until each Reel shows scheduled. Do not claim a
   post is scheduled unless you verified it.
5. Record every item: write a JSON list and run `python3 pub/schedule.py record items.json`
   (id `"<DATE>/<video id>"`, type short|long, publishAt, youtube {videoId}, instagram {postId}).
   Each recorded item must include a `cover` object (`file`, `youtubeImageId`, and for Shorts
   with Instagram `instagramCoverId`, plus `status` `attached` or `missing`). For a YouTube
   Studio upload, set `youtubeImageId` to the Studio thumbnail or cover confirmation.
   Then run `python3 pub/schedule.py check items.json`.
6. If YouTube Studio is not signed in, stop the YouTube uploads, finish Instagram if you can,
   and put `YouTube Studio not signed in` at the top of the final report.

## 7. Finish

- `git add pub/ledger.json sessions/<DATE> studio/specs` (never mp4/wav), commit, push to main.
- Run `python3 pub/schedule.py check` on the items JSON you recorded. If it exits non-zero,
  the run is not complete.
- Final report (Roman Hinglish, short): the one members video added (lesson title, length, course link), each
  YouTube/Instagram item with date-time IST, link, and cover or thumbnail status (attached or
  missing), anything blocked and the exact link or step Amit must do. Do not claim anything you
  did not verify. If any cover is missing, say so first. If `SESSION_OUT/job_warnings.txt` or
  `studio/build/<id>/job_warning.txt` exists, or `make.py` printed a `WARNING:` about separate
  Zoom files, put that warning first, ahead of the cover line. Say which face source was used
  (active_speaker native size, or combined-file tile).
