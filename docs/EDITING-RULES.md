# Production brief (shared by all editor agents)

Goal: final, publish-ready, heavily edited videos from the 4 Dec 2026 Friday Mastermind recording,
for a COLD audience (Indian coaches / business owners not yet customers). The creator (Amit Patel)
will not review drafts: what you render is what gets scheduled on YouTube. Quality bar: premium
Indian business-reels edit. Nothing paid: no ElevenLabs or other paid APIs.

## Inputs
- Plan (titles, hooks, captions, chapters, visual cues, verification notes): plan/content-plan.md and plan/edit-list.json
  (all paths relative to /home/user/zoom/2026-12-04/). Start from your items there, improve if needed.
- Engine: studio/ (read studio/README.md fully first). Sample spec to copy patterns from:
  studio/specs/reel_free_lead.json (reel) and studio/specs/long_free_lead_demo.json (16:9).
- Word timings: run `python3 tools/transcribe_range.py <start> <end> specs/work/<id>_words.json --threads 2`
  from studio/ for every range you use (Whisper output is Devanagari + English; YOU write the
  Roman Hinglish caption words, keeping timings). If Whisper drops a stretch, re-run on the sub-range.
  The full-session Whisper job is PAUSED on purpose; do not resume, kill or touch transcript/.

## Hard rules
1. Only Amit's own voice. Never include a member's voice, face, name, or business details.
   Where edit-list `avoid_screen` ranges overlap your cut, use face/graphic layouts only (no
   `screen` / `split` showing the shared screen there). Blur or avoid ad-spend numbers on dashboards.
2. Verify every cut point and every number by the Whisper words (the plan lists items checked
   only against the garbled Zoom transcript: re-verify those). Never put a number on screen that
   he did not clearly say. Drop unclear claims.
3. Each piece starts with the hook in the first 1 to 3 s (open on his strongest line; you may
   reorder ranges so the payoff line comes first as a cold open), one idea, clean ending, CTA card.
4. Tight pacing: cut dead air, fillers, restarts and repeated phrases with keep ranges.
5. Reels: a new visual roughly every 1 s (beats, layout changes, punch-ins), word-by-word captions.
   YouTube long: visual every 2 to 4 s, chapter cards, "coming up" montage in first 15 s,
   lower third, end screen. Target 3.5 to 6 min final (do not pad; shorter is fine if tight).
6. On-screen text in Roman Hinglish; never Devanagari; never the em dash or en dash characters.
7. CTA: reels: "Comment '<KEYWORD>' karo" style from the plan; long: subscribe + "Free webinar
   ka link description mein".

## Rendering (shared CPU, 4 cores; several editors work in parallel)
- Prepare and `--check` your spec freely, but wrap every RENDER (full, --frames, --stills-only)
  in the shared lock so only one render runs at a time:
  `flock /tmp/studio-render.lock python3 make.py specs/<id>.json --concurrency 3`
- Use `--frames` partial renders for QA iterations instead of full re-renders.
- QA every output: extract frames (tools/qa_frames.py or ffmpeg) and LOOK at them; check caption
  sync at a few points, safe zones, no screen in avoid ranges, no overlapping/cut-off text,
  thumbnail/cover readable at small size. Each cover or thumbnail must be checked at small size
  against those design rules (face emotion, result visual, short text, safe area). Fix and
  re-render as needed.

## Outputs per item
- output/reels/<id>.mp4 or output/youtube/<id>.mp4
- output/thumbnails/<id>.png, plus for long videos a JPG copy under 2 MB at
  output/thumbnails/<id>.jpg (YouTube thumbnail limit). Covers and thumbnails are mandatory
  for every item (see also RUNBOOK.md hard rule 7). Designer quality, viral style, not a
  basic or text-only card. Curiosity gap: the viewer should feel they must watch. Visual
  first, text second. One person (Amit) with a clear emotion, plus a visual of the result or
  dream the video delivers, so the thumbnail alone shows what is inside. Short punchy text,
  max about 4 words, Roman Hinglish or English. Long: 1280x720 16:9. Short and Reel cover:
  1080x1920 9:16, with face, result visual, and text inside the center 1080x1350 safe area
  (Instagram grid crop). The Remotion still can be a starting frame; if it is only a face
  plus huge text, build a stronger still before handoff.
- output/meta/<id>.json: {"id","type":"reel"|"long","file","thumbnail","title" (YouTube title,
  <=95 chars; for reels a Shorts title ending with " #shorts"), "description" (YouTube
  description; long: include chapter timestamps computed from the FINAL edited video and
  "[WEBINAR LINK]" placeholder), "tags" (list, <=15), "ig_caption" (reels only: Instagram
  caption with hashtags), "duration_sec"}. No em/en dashes anywhere.
