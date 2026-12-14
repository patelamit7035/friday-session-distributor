# Amit Patel Studio: code-driven reel and YouTube editing engine

Remotion (React) engine that turns cuts of the Zoom recording into heavily edited
Instagram Reels (1080x1920) and YouTube videos (1920x1080), plus covers and thumbnails.
Everything is driven by one JSON spec per output video. No paid services, no network at
render time (local fonts, lucide icons, SFX synthesised with ffmpeg).

```
studio/
  make.py            spec -> cut media -> props -> render (entry point)
  render.mjs         Remotion bundle + renderMedia + renderStill (called by make.py)
  specs/             one JSON spec per output video (+ specs/work/ whisper dumps)
  src/               compositions: Reel.tsx, Long.tsx, Stills.tsx (Thumbnail, Cover)
    components/      Background, Media (face/screen), Captions, Overlays, beats/Beats.tsx
    lib/             timeline (pages, layouts, SFX), camera (zooms), anim helpers, fonts
  public/fonts       Inter / Inter Display (copied from /usr/share/fonts/opentype/inter)
  public/sfx         pop, tick, click, ding, coin, hit, whoosh, swoosh, riser, buzz, bubble
  tools/             transcribe_range.py (faster-whisper), gen_sfx.sh (re-synthesise SFX)
  build/<id>/        per-video work dir: public/media (cut clips), props.json, bundle
```

Outputs go to `/home/user/zoom/2026-12-04/output/`:
`reels/<id>.mp4`, `youtube/<id>.mp4`, `thumbnails/<id>.png` (reel cover 1080x1920 or
YouTube thumbnail 1280x720).

## Usage

```bash
cd /home/user/zoom/2026-12-04/studio
python3 make.py specs/reel_free_lead.json                 # full pipeline
python3 make.py specs/reel_free_lead.json --check         # validate + timing/density report only
python3 make.py specs/reel_free_lead.json --prep-only     # cut media + props, no render
python3 make.py specs/reel_free_lead.json --skip-prep     # re-map spec + re-render, reuse cut media
python3 make.py specs/reel_free_lead.json --skip-prep --frames 0-149   # QA render of a range
python3 make.py specs/reel_free_lead.json --stills-only   # only cover / thumbnail
python3 make.py specs/x.json --concurrency 2              # Remotion concurrency (default 2)
npx remotion studio src/index.ts --props build/<id>/props.json --public-dir build/<id>/public   # live preview
```

Word timings for a new clip:

```bash
python3 tools/transcribe_range.py 5590 5660 specs/work/<id>_words.json --threads 2
```
(faster-whisper large-v3-turbo, language hi, word timestamps, reads the 16 kHz WAV range as
a float32 array; times in the output are SOURCE seconds. If Whisper drops a stretch, rerun on
that sub-range; it happens on long pauses.)

### What make.py does

1. Validates the spec (unknown beat types/layouts, Devanagari, em/en dashes are errors).
2. Snaps every `keep` boundary off voiced audio (nearest quiet 10 ms within 120 ms, using the
   WAV) and onto the 30 fps grid, so audio and video segments have identical lengths (no drift).
3. One ffmpeg pass: accurate re-encoded trims of each range, 8 ms audio fades at each cut (no
   clicks), concat, then splits into `face.mp4` (webcam tile, name label cropped off, lanczos
   4.5x upscale + mild unsharp), `screen.mp4` (shared screen area) and audio.
4. Two-pass `loudnorm` to -14 LUFS (TP -1.5).
5. Remaps all spec times (words, beats, beat items, layouts, chapters...) from source to edited
   time. A time inside a removed gap snaps to the next kept range (ends snap to the previous).
6. Extracts face stills (thumbnail frame, last frame for the CTA/end screen).
7. Writes `build/<id>/props.json`, prints a density report (longest stretch with no new
   visual), renders the MP4 and the cover/thumbnail with Remotion (headless shell at
   `/opt/pw-browsers/...`, concurrency 2).

## Spec format

All times are SOURCE seconds (number) or `"HH:MM:SS(.s)"` strings. Text must be Roman
Hinglish. Keys not listed are ignored (use `"notes"` freely).

```jsonc
{
  "id": "reel_free_lead",              // output file name
  "type": "reel",                      // "reel" 1080x1920 | "long" 1920x1080, always 30 fps
  "source": "/home/user/zoom/raw/dec04.mp4",   // optional (default shown)
  "wav": "/home/user/zoom/raw/dec04.wav",      // optional, used for cut snapping
  "snapCuts": true,                    // optional
  "loudness": -14,                     // optional LUFS target
  "sourceLayout": {                    // optional, Zoom layout in source pixels
    "screen": [0, 0, 1470, 956],       // shared-screen area (rect coordinates are inside this)
    "face": [1470, 0, 320, 180],       // webcam tile
    "faceCrop": [0, 0, 320, 146],      // part of the tile to use (drops the name label)
    "content": [0, 222, 1470, 678]     // useful screen area: zooms never reveal browser tabs
  },
  "keep": [[5599.22, 5603.38], [5603.86, 5606.98]],  // ordered ranges to keep (jump cuts)

  "words": [                           // per-word captions, SOURCE time
    [5605.46, 5605.70, "junk", "bad"], // optional 4th: true|"accent"|"good"|"bad"|"white"
    [5605.70, 5606.00, "lead", "bad"]
  ],
  "hook": {"text": "Free lead = Junk lead", "highlight": ["Junk lead"],
           "highlightColor": "bad", "sub": "Meta ads ka sach", "duration": 3.0},
  "layouts": [                         // base layout timeline (layout holds until the next one)
    {"t": 5599.22, "layout": "face"},
    {"t": 5602.34, "layout": "split", "rect": [110, 500, 900, 250]},  // rect = screen focus
    {"t": 5630, "end": 5632, "layout": "screen", "rect": [80, 250, 1160, 520]}
  ],
  "beats": [ /* see below */ ],
  "cta": {"text": "Comment 'FUNNEL' karo", "keyword": "FUNNEL", "sub": "Structure bhejta hoon",
          "icon": "MessageCircle", "duration": 3.2, "mode": "append"},   // or "overlay"
  "thumbnail": {"t": 5605.6, "title": "Free lead = Junk lead", "highlight": ["Junk lead"],
                "subtitle": "Meta ads ka sach", "icon": "Filter", "badge": "₹27"},
  "cover": {"title": "...", "highlight": ["..."], "subtitle": "...", "icon": "Filter"},
  "style": {"faceCenter": [0.5, 0.45], "captionSize": 74, "captionMaxWords": 3,
            "captionMaxChars": 16, "captionUppercase": true, "captionY": 1200,
            "sfxVolume": 0.32, "accent": "#FFD400", "brandName": "Amit Patel"},

  // long only
  "hookMontage": {"ranges": [[6010, 6013.5], [7120, 7124]], "label": "COMING UP"},
  "chapters": [{"t": 5640, "title": "Filter lead kaise banti hai"}],   // 2.2 s full-screen card
  "lowerThird": {"t": 5602, "name": "Amit Patel", "title": "One-Person System", "duration": 5},
  "endScreen": {"title": "Agla step?", "text": "Comment 'SYSTEM' karo", "duration": 8}
}
```

`thumbnail.t` / `cover` pick the face frame (source time). For reels the PNG written is the
cover (1080x1920); for long videos it is the YouTube thumbnail (1280x720). `badge` is
thumbnail-only.

Cover and thumbnail design (mandatory, see RUNBOOK.md hard rule 7 and docs/EDITING-RULES.md):
the still must be designer quality, not a basic text card. Visual first, text second. Show
Amit with a clear emotion and a visual of the result or dream the video delivers. Short
punchy text, max about 4 words. For reels, keep face, visual, and text inside the center
1080x1350 of the 1080x1920 cover. A missing cover or thumbnail means the weekly job is not
complete (`pub/schedule.py check`).

### Layouts

| layout    | reel (1080x1920)                                                  | long (1920x1080)                         |
|-----------|-------------------------------------------------------------------|------------------------------------------|
| `face`    | face panel (top ~1130 px) with auto punch-ins, name tag, captions below, compact beats under captions | full-frame face with punch-ins |
| `split`   | face top, screen bottom zoomed to `rect`, accent seam, captions on the seam | screen left zoomed to `rect`, face card right |
| `screen`  | screen band zoomed to `rect`, no face bubble                      | screen full frame zoomed to `rect` + rounded-square face inset |
| `graphic` | animated background, full-stage beat, no face bubble              | same, 16:9 stage, no face bubble         |

Face camera: the punch-in level alternates (1.0 / 1.16) on every jump cut and on pauses
(min 1.6 s apart) with a slow push-in inside each shot, so jump cuts look intentional.
Every layout change gets a settle zoom, a short white flash and a swoosh.

**No circular face bubble (Amit, 14 Dec 2026).** Do not crop the webcam into a circle anywhere:
not on `graphic`, not on reel `screen`, not on the reel CTA card, not on the long end screen.
A circle on the 320x180 tile often framed only the teeth or only the eyes. The reel CTA card
fills the vertical safe zone (y 220 to 1540) with the keyword card, so removing the bubble does
not leave an empty band above it. The long end screen is a 16:9 next-video slot beside a
subscribe panel (brand name + subscribe button), not a face circle. Face, split, and the
rounded-square insets on long `screen` and `split` still show the full face.

### Beats

Common keys: `t` (start), `end` (or `dur`, default 1.4 s), `type`, optional `layout` (forces
the layout while the beat is on screen), `mode` (`full` | `compact` | `auto`: full on
`graphic`, compact chip elsewhere), `color` (`accent` | `good` | `bad` | `white` | `#hex`),
`sfx` (SFX name or `false`). Item lists accept per-item `t` (source time) so items land on
the spoken word; otherwise they are staggered.

| type      | keys | visual |
|-----------|------|--------|
| `keyword` | `text`, `sub`, `icon` | big kinetic words, underline swipe |
| `icon`    | `icon` (lucide name), `label`, `sub` | icon badge + label (chip in compact) |
| `number`  | `values` [27,99,199], `times`, `prefix` "₹", `suffix`, `label`, `sub` | animated counters, latest highlighted |
| `stat`    | `value` "3x" / "40%", `label`, `sub`, `icon` | big counting stat |
| `flow`    | `items` [{text, icon, color, t}], `title` | nodes appear one by one with arrows (vertical on reels) |
| `list`    | `items`, `title` | checklist rows ticking in |
| `compare` | `left` / `right` {title, icon, items} | bad (red X) vs good (green tick) columns |
| `quote`   | `text`, `author`, `items` (words to highlight) | pull-quote card, words light up |
| `warning` | `text`, `icon`, `sub` | red alert badge + banner, shake |
| `burst`   | `items` (icons), `text` | icons exploding outward |
| `funnel`  | `items`, `title` | funnel stages narrowing, last stage green |
| `chips`   | `items`, `title` | pill chips popping in |
| `screen`  | `rect`, `layout` | camera move onto a rect of the shared screen (split on reels) |
| `face`    | `zoom` (default 1.3) | springy face punch-in |

Icons: any lucide-react 1.x name (`Megaphone`, `Users`, `Trash`, `IndianRupee`, `Funnel`,
`TrendingUp`, `BadgeCheck`, `PhoneCall`, `Target`, ...). The full list is in
`public/icon-names.json`; unknown names fail validation. Old names `Filter`, `Trash2`,
`TriangleAlert`, `PlayCircle`, `Youtube` are aliased.

### Safe zones (reels)

Key content stays between y=220 and y=1540: captions at y 1200 (face), 868 (split seam),
1245 (graphic), 1235 (screen); full-stage beats in y 250..1150; compact beats y 1290..1530.
The progress bar sits at the very top.

### Editing guidance for spec writers

- Reels: a new visual every 1 to 1.5 s. `--check` prints the longest gaps; anything over 2 s
  is flagged. Jump cuts, layout changes, beats and beat items all count.
- Keep beats short (1 to 3 s) and aligned to the spoken word (`t` = word start).
- Use `graphic` beats for ideas (flow, list, compare, number), `split`/`screen` when he
  draws or demos, `face` with compact chips for emotional lines.
- Never write Devanagari or em/en dashes in specs: validation fails.

## QA

```bash
python3 tools/qa_frames.py build/<id>/props.json ../output/reels/<id>.mp4 /tmp/qa 1.0 5.9 12.5
```
extracts frames at edited times, writes a contact sheet (`sheet.png`) and prints which caption
word and beats should be on screen at each time. Face-bubble check: graphic, reel screen, the
CTA card, and the long end screen must not show Amit's face inside a circle. A circle cropped
to the webcam means re-render. For a sync check, re-transcribe the render
(`tools/transcribe_range.py 0 <dur> out.json --wav render16k.wav`) and compare word starts;
the sample reel measured a mean offset of -0.01 s, max 0.10 s.

## Known limitations

- The webcam tile is 320x180, so the face is soft even after lanczos + unsharp; layouts keep
  the face at or below ~8x upscale (no full-bleed 9:16 face on purpose).
- Whisper may skip stretches after long pauses; re-run `tools/transcribe_range.py` on the gap.
- Render speed on this 4-core box (shared with a background Whisper job) is roughly 10 s of
  video per minute at concurrency 2.
