#!/usr/bin/env python3
"""Spec -> edited clip -> Remotion render -> MP4 + cover/thumbnail.

Usage:
  python3 make.py specs/<id>.json                 # full pipeline
  python3 make.py specs/<id>.json --prep-only     # cut media + write props, no render
  python3 make.py specs/<id>.json --skip-prep     # reuse cut media, re-map props, render
  python3 make.py specs/<id>.json --frames 0-149  # partial render (QA)
  python3 make.py specs/<id>.json --stills-only   # only cover / thumbnail
  python3 make.py specs/<id>.json --check         # validate + timing report only

All times in the spec are SOURCE seconds (seconds into the raw recording). make.py remaps
them to EDITED time for the composition. See README.md for the full spec format.
"""
import argparse
import json
import math
import os
import shutil
import subprocess
import sys
import time
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import av_sync
import face_crop
OUT_ROOT = os.environ.get("SESSION_OUT", os.path.abspath(os.path.join(HERE, "..", "output")))
DEFAULT_SOURCE = os.environ.get("SESSION_SRC", "/home/user/zoom/raw/session.mp4")
DEFAULT_WAV = os.environ.get("SESSION_WAV", "/home/user/zoom/raw/session.wav")
BEAT_TYPES = {"keyword", "icon", "number", "flow", "list", "compare", "quote", "screen", "face",
              "stat", "warning", "burst", "funnel", "chips"}
LAYOUTS = {"face", "split", "graphic", "screen"}
FADE = 0.008  # seconds of audio micro-fade at every cut (prevents clicks)
FALLBACK_WARNING = (
    "WARNING: separate Zoom files are missing for this session "
    "(need an active_speaker video and a shared_screen video). "
    "Falling back to the combined recording. The face is cropped from the small "
    "webcam tile and upscaled, so it will look soft. Put this warning in the job report."
)


def log(*a):
    print("[make]", *a, flush=True)


def die(msg):
    print(f"[make] ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def run(cmd, quiet=True):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout[-3000:], r.stderr[-3000:], file=sys.stderr)
        die(f"command failed: {' '.join(cmd[:6])} ...")
    return r


def ts(v):
    """Accept 5593, 5593.2, "01:33:13", "1:33:13.5", "93:13"."""
    if isinstance(v, (int, float)):
        return float(v)
    parts = [float(x) for x in str(v).strip().split(":")]
    t = 0.0
    for p in parts:
        t = t * 60 + p
    return t


# ----------------------------------------------------------------------------- spec
def load_spec(path):
    with open(path, encoding="utf-8") as f:
        spec = json.load(f)
    errs = []
    for k in ("id", "type", "keep"):
        if k not in spec:
            errs.append(f"missing '{k}'")
    if spec.get("type") not in ("reel", "long"):
        errs.append("type must be 'reel' or 'long'")
    keep = [[ts(a), ts(b)] for a, b in spec.get("keep", [])]
    for i, (a, b) in enumerate(keep):
        if b <= a:
            errs.append(f"keep[{i}] end <= start")
    for i, b in enumerate(spec.get("beats", [])):
        if b.get("type") not in BEAT_TYPES:
            errs.append(f"beats[{i}] unknown type {b.get('type')!r} (known: {sorted(BEAT_TYPES)})")
        if "t" not in b:
            errs.append(f"beats[{i}] missing 't'")
        if b.get("layout") and b["layout"] not in LAYOUTS:
            errs.append(f"beats[{i}] unknown layout {b['layout']!r}")
    for i, l in enumerate(spec.get("layouts", [])):
        if l.get("layout") not in LAYOUTS:
            errs.append(f"layouts[{i}] unknown layout {l.get('layout')!r}")
    for i, w in enumerate(spec.get("words", [])):
        if not (isinstance(w, list) and len(w) >= 3):
            errs.append(f"words[{i}] must be [start, end, text, (emph)]")
    for k in ("hook", "cta", "thumbnail"):
        if k in spec and not isinstance(spec[k], dict):
            errs.append(f"'{k}' must be an object")
    # icon names (lucide-react); aliases mirror ICON_ALIASES in src/lib/anim.ts
    names_path = os.path.join(HERE, "public", "icon-names.json")
    if os.path.exists(names_path):
        known = set(json.load(open(names_path))) | {"Filter", "Trash2", "TriangleAlert", "AlertTriangle", "Warning",
                                                     "PlayCircle", "Youtube", "Instagram", "Whatsapp", "WhatsApp", "Rupee"}
        def walk(o, where):
            if isinstance(o, dict):
                for k, v in o.items():
                    if k == "icon" and isinstance(v, str):
                        pas = "".join(x[:1].upper() + x[1:] for x in v.replace("-", " ").replace("_", " ").split())
                        if v not in known and pas not in known:
                            errs.append(f"unknown lucide icon {v!r} at {where} (see public/icon-names.json)")
                    else:
                        walk(v, f"{where}.{k}")
            elif isinstance(o, list):
                for i, v in enumerate(o):
                    walk(v, f"{where}[{i}]")
        walk(spec, "spec")
    txt = json.dumps(spec, ensure_ascii=False)
    if "\u2014" in txt or "\u2013" in txt:
        errs.append("spec contains an em/en dash; use '-' or rephrase (house style)")
    if any("ऀ" <= ch <= "ॿ" for ch in txt):
        errs.append("spec contains Devanagari; on-screen text must be Roman Hinglish")
    if errs:
        die("invalid spec:\n  " + "\n  ".join(errs))
    spec["keep"] = keep
    return spec


# ----------------------------------------------------------------------------- media probing
def probe(path):
    r = run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,r_frame_rate,width,height:format=duration",
             "-of", "json", path])
    j = json.loads(r.stdout)
    v = next(s for s in j["streams"] if s["codec_type"] == "video")
    num, den = v["r_frame_rate"].split("/")
    return {"fps": float(num) / float(den), "duration": float(j["format"]["duration"]),
            "w": v["width"], "h": v["height"]}


class Wav:
    def __init__(self, path):
        self.path = path
        self.ok = os.path.exists(path)
        if self.ok:
            self.w = wave.open(path)
            self.sr = self.w.getframerate()

    def rms_db(self, a, b, hop=0.01):
        self.w.setpos(max(0, int(a * self.sr)))
        x = np.frombuffer(self.w.readframes(int((b - a) * self.sr)), dtype=np.int16).astype(np.float32) / 32768
        n = int(hop * self.sr)
        if len(x) < n:
            return np.array([0.0])
        m = len(x) // n
        x = x[: m * n].reshape(m, n)
        return 20 * np.log10(np.sqrt((x ** 2).mean(axis=1)) + 1e-9)


def snap_ranges(keep, wav, window=0.12):
    """Nudge keep boundaries off speech: if a boundary sits on voiced audio, move it to the nearest
    quiet 10 ms frame within +-window (quiet = within 8 dB of the local minimum). Boundaries already
    in a pause stay where they are, so trimmed dead air is not added back."""
    if not wav.ok:
        return keep

    def nearest_quiet(t):
        r = wav.rms_db(t - window, t + window)
        thr = max(float(r.min()) + 8.0, -60.0)
        c = int(round(window / 0.01))
        if c < len(r) and r[c] <= thr:
            return t
        quiet = np.where(r <= thr)[0]
        if not len(quiet):
            return t
        j = quiet[np.argmin(np.abs(quiet - c))]
        return t - window + j * 0.01 + 0.005

    return [[round(nearest_quiet(a), 3), round(nearest_quiet(b), 3)] for a, b in keep]


def grid(keep, fps, story=False):
    """Snap to the 30 fps output frame grid so audio and video segment lengths are identical (no drift).
    story=False (default, reels): ranges are sorted chronologically and overlaps merged.
    story=True (long default, or spec "storyOrder": true): the given order is kept (non-chronological
    edits, e.g. a cold open taken from later in the session); only consecutive overlapping ranges merge."""
    fr = 1.0 / fps
    out = []
    for a, b in keep:
        a2 = round(a / fr) * fr
        b2 = round(b / fr) * fr
        if b2 - a2 >= fr * 3:
            out.append([round(a2, 4), round(b2, 4)])
    merged = []
    for a, b in (out if story else sorted(out)):
        if merged and merged[-1][0] - 1e-6 <= a <= merged[-1][1] + 1e-6:
            merged[-1][1] = max(merged[-1][1], b)
        else:
            merged.append([a, b])
    return merged


# ----------------------------------------------------------------------------- timeline mapping
class Timeline:
    def __init__(self, segs):
        # segs: list of dict(a, b, o (edited start), kind)
        self.segs = segs
        self.duration = sum(s["b"] - s["a"] for s in segs)

    def main(self):
        return [s for s in self.segs if s["kind"] == "main"]

    def map(self, t, side="next"):
        """Source time -> edited time on the main timeline. Times inside a removed gap snap to the
        next kept range ('next') or the previous one ('prev'). Returns None if outside everything."""
        m = self.main()
        for s in m:
            if s["a"] - 1e-6 <= t <= s["b"] + 1e-6:
                return s["o"] + (min(max(t, s["a"]), s["b"]) - s["a"])
        # order-independent (keep ranges may be in story order, not chronological)
        if side == "next":
            nxt = [s for s in m if s["a"] > t]
            return min(nxt, key=lambda s: s["a"])["o"] if nxt else None
        prv = [s for s in m if s["b"] < t]
        if not prv:
            return None
        prev = max(prv, key=lambda s: s["b"])
        return prev["o"] + (prev["b"] - prev["a"])

    def map_words(self, words):
        out = []
        for w in words:
            s, e, txt = ts(w[0]), ts(w[1]), str(w[2])
            emph = w[3] if len(w) > 3 else None
            mid = (s + e) / 2
            for sg in self.segs:
                if sg["a"] - 0.02 <= mid <= sg["b"] + 0.02:
                    s2 = sg["o"] + max(0.0, s - sg["a"])
                    e2 = sg["o"] + min(sg["b"] - sg["a"], e - sg["a"])
                    if e2 - s2 < 0.06:
                        e2 = s2 + 0.06
                    d = {"s": round(s2, 3), "e": round(e2, 3), "t": txt}
                    if emph:
                        d["emph"] = emph
                    out.append(d)
        out.sort(key=lambda d: d["s"])
        return out


def build_timeline(spec, keep):
    """Montage ranges ("COMING UP" teaser) go first by default; hookMontage.after = N inserts them
    after the first N kept ranges, or hookMontage.afterT = source time inserts them after the kept
    range that contains / ends at that time (cold open first, then the teaser)."""
    segs = []
    o = 0.0
    montage = spec.get("_montage", [])
    hm = spec.get("hookMontage", {}) or {}
    after = 0
    if montage and "afterT" in hm:
        at = ts(hm["afterT"])
        after = next((i + 1 for i, (a, b) in enumerate(keep) if a - 0.05 <= at <= b + 0.35), 0)
    elif montage:
        after = int(hm.get("after", 0))

    def add_montage():
        nonlocal o
        for a, b in montage:
            segs.append({"a": a, "b": b, "o": o, "kind": "montage"})
            o += b - a

    for i, (a, b) in enumerate(keep):
        if i == after:
            add_montage()
        segs.append({"a": a, "b": b, "o": o, "kind": "main"})
        o += b - a
    if after >= len(keep):
        add_montage()
    return Timeline(segs)


# ----------------------------------------------------------------------------- separate Zoom files
def job_warn(msg):
    """Print a warning and remember it for the Saturday job report."""
    log(msg)
    out = os.environ.get("SESSION_OUT")
    if not out:
        return
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "job_warnings.txt")
    prev = open(path, encoding="utf-8").read() if os.path.exists(path) else ""
    if msg not in prev:
        with open(path, "a", encoding="utf-8") as f:
            f.write(msg + "\n")


def _opt_float(spec, spec_key, env_key, manifest_role, manifest):
    if spec_key in spec and spec[spec_key] is not None:
        return float(spec[spec_key])
    env = os.environ.get(env_key)
    if env not in (None, ""):
        return float(env)
    info = (manifest.get("files") or {}).get(manifest_role) or {}
    if "offsetSec" in info:
        return float(info["offsetSec"])
    return 0.0


def resolve_sources(spec, src):
    """Speaker file for the face, shared-screen file for screen layouts.

    The combined file stays the reference clock (word timings, audio). A missing
    speaker or screen file falls back to the combined-file tile crop and warns.
    sourceLayout.mode = "combined" keeps the tile path on purpose.
    """
    manifest = {}
    manifest_path = spec.get("sources") or os.environ.get("SESSION_SOURCES")
    if manifest_path and os.path.exists(manifest_path):
        with open(manifest_path, encoding="utf-8") as f:
            manifest = json.load(f)
    files = manifest.get("files") or {}

    def pick(spec_key, env_key, role):
        return spec.get(spec_key) or os.environ.get(env_key) or (files.get(role) or {}).get("path")

    face = pick("sourceFace", "SESSION_FACE", "face")
    screen = pick("sourceScreen", "SESSION_SCREEN", "screen")
    face_off = _opt_float(spec, "faceOffset", "SESSION_FACE_OFFSET", "face", manifest)
    screen_off = _opt_float(spec, "screenOffset", "SESSION_SCREEN_OFFSET", "screen", manifest)
    forced = (spec.get("sourceLayout") or {}).get("mode")
    plan = {
        "mode": "combined", "face": face, "screen": screen,
        "faceOffset": face_off, "screenOffset": screen_off, "manifest": manifest,
        "haveTimestamps": bool((files.get("face") or {}).get("recordingStart") or (files.get("screen") or {}).get("recordingStart")),
        "warning": None,
    }
    if forced == "combined":
        log("sourceLayout.mode is combined; face stays on the combined-file tile")
        return plan
    missing = []
    if not face or not os.path.exists(face):
        missing.append("active_speaker")
    if not screen or not os.path.exists(screen):
        missing.append("shared_screen")
    if missing:
        if manifest.get("warning"):
            msg = manifest["warning"]
        elif missing == ["active_speaker", "shared_screen"]:
            msg = FALLBACK_WARNING
        else:
            msg = (
                "WARNING: separate Zoom files are incomplete for this session "
                f"(missing {', '.join(missing)}). "
                "Falling back to the combined recording. The face is cropped from the small "
                "webcam tile and upscaled, so it will look soft. Put this warning in the job report."
            )
        plan["warning"] = msg
        job_warn(msg)
        return plan
    plan["mode"] = "separate"
    plan["face"] = face
    plan["screen"] = screen
    log(f"separate Zoom files: speaker {face}, screen {screen}, reference clock {src}")
    log(f"offsets (file_time = reference_time - offset): face {face_off:+.3f}s, screen {screen_off:+.3f}s")
    return plan


def read_pcm(path, start, dur, sr=16000):
    if dur < 1:
        return None
    if start < 0:
        dur += start
        start = 0.0
    if dur < 1:
        return None
    r = subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-ss", f"{max(0.0, start):.3f}", "-t", f"{dur:.3f}",
         "-i", path, "-vn", "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"],
        capture_output=True)
    if r.returncode != 0 or len(r.stdout) < sr:
        return None
    return np.frombuffer(r.stdout, dtype=np.int16).astype(np.float32) / 32768.0


def refine_offsets(plan, wav_path, keep):
    """Nudge recording_start offsets with a short audio cross-correlation."""
    if plan["mode"] != "separate" or not keep or not os.path.exists(wav_path):
        if plan["mode"] == "separate" and not os.path.exists(wav_path):
            log("sync: no reference wav, keeping recording_start offsets")
        return plan
    a, b = max(keep, key=lambda r: r[1] - r[0])
    win = min(8.0, max(3.0, (b - a) * 0.5))
    t0 = min(b - win, a + min(5.0, (b - a) * 0.25))
    t0 = max(a, t0)
    search = 3.0 if plan.get("haveTimestamps") else 8.0
    for role, key, path in (("face", "faceOffset", plan["face"]), ("screen", "screenOffset", plan["screen"])):
        coarse = float(plan[key])
        file_t0 = t0 - coarse
        search_i = search
        if file_t0 - search_i < 0:
            search_i = max(0.4, file_t0)
        start = file_t0 - search_i
        ref = read_pcm(wav_path, t0, win)
        other = read_pcm(path, start, win + 2 * search_i)
        if ref is None or other is None:
            log(f"sync {role}: no shared audio, keeping recording_start offset {coarse:.3f}s")
            continue
        refined, peak = av_sync.refine_offset(ref, other, 16000, coarse, search_i)
        chosen, ok = av_sync.accept_offset(coarse, refined, peak, max_shift=search_i + 0.05)
        how = "audio cross-correlation" if ok else "recording_start (weak correlation, timestamp kept)"
        log(f"sync {role}: recording_start {coarse:+.3f}s, xcorr {refined:+.3f}s peak {peak:.2f} -> {chosen:+.3f}s via {how}")
        plan[key] = chosen
    return plan


def sample_face_box(path, times, frame_w, frame_h):
    sw, sh = 160, 90
    boxes = []
    for t in times:
        if t < 0:
            continue
        r = subprocess.run(
            ["ffmpeg", "-hide_banner", "-loglevel", "error", "-ss", f"{t:.3f}", "-i", path,
             "-frames:v", "1", "-vf", f"scale={sw}:{sh}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
            capture_output=True)
        if len(r.stdout) != sw * sh * 3:
            continue
        rgb = np.frombuffer(r.stdout, dtype=np.uint8).reshape(sh, sw, 3)
        boxes.append(face_crop.detect_face_box(rgb))
    return face_crop.median_face_box(boxes, (sw, sh), (frame_w, frame_h))


def screen_geometry(info, spec):
    """Screen pixels. A separate shared_screen file is already the screen, so the
    old tile rect [0, 0, 1470, 956] is the whole file and is not cropped again."""
    w, h = int(info["w"]), int(info["h"])
    lay = spec.get("sourceLayout") or {}
    rect = lay.get("screen")
    if rect and len(rect) == 4:
        sx, sy, sw, sh = [int(v) for v in rect]
        if abs(sw - w) <= 4 and abs(sh - h) <= 4 and sx <= 4 and sy <= 4:
            rect = None
        elif sx >= 0 and sy >= 0 and sx + sw <= w + 2 and sy + sh <= h + 2 and sw > 64 and sh > 64 and (sw < w - 8 or sh < h - 8):
            ew, eh = sw - (sw % 2), sh - (sh % 2)
            return ew, eh, f"crop={ew}:{eh}:{sx}:{sy},setsar=1"
        else:
            log("screen file size does not match sourceLayout.screen; using the full shared-screen file")
            rect = None
    ew, eh = w - (w % 2), h - (h % 2)
    if ew != w or eh != h:
        return ew, eh, f"crop={ew}:{eh}:0:0,setsar=1"
    return ew, eh, "setsar=1"


def clamp_content(content, sw, sh):
    if not content or len(content) != 4:
        return None
    x, y, w, h = content
    if x >= sw or y >= sh or w <= 1 or h <= 1:
        log("content rect is outside the screen file; ignoring it")
        return None
    return [int(x), int(y), int(min(w, sw - x)), int(min(h, sh - y))]


def video_window(a, b, offset):
    """Map a reference range onto a file. pad is silence/clone at the start when the file begins later."""
    fa, fb = a - offset, b - offset
    pad = max(0.0, -fa)
    fa = max(0.0, fa)
    if fb < fa + 0.04:
        fb = fa + 0.04
    return fa, fb, pad


# ----------------------------------------------------------------------------- media prep
def cut_media_segmented(spec, tl, src, work):
    """Memory-safe variant for edits with many ranges (long videos): one small ffmpeg pass per kept
    range (face / screen / audio pieces, same filters as cut_media), then a stream-copy concat.
    The single-pass graph in cut_media re-uses one decoded input for many trims, which makes ffmpeg
    buffer raw frames between ranges (several GB for 60+ ranges)."""
    lay = spec.get("sourceLayout", {})
    sx, sy, sw, sh = lay.get("screen", [0, 0, 1470, 956])
    fx, fy, fw, fh = lay.get("face", [1470, 0, 320, 180])
    fcx, fcy, fcw, fch = lay.get("faceCrop", [0, 0, 320, 146])
    face_out_w = int(lay.get("faceUpscaleWidth", 1440))
    face_out_h = int(round(face_out_w * fch / fcw / 2) * 2)
    seg_dir = os.path.join(work, "segs")
    os.makedirs(seg_dir, exist_ok=True)
    enc = ["-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-g", "15", "-bf", "0"]
    lists = {"face": [], "screen": [], "audio": []}
    t0 = time.time()
    for k, sg in enumerate(tl.segs):
        a0 = max(0.0, sg["a"] - 1.0)
        a = sg["a"] - a0
        b = sg["b"] - a0
        L = b - a
        fc = (f"[0:v]fps=30,trim=start={a - 0.002:.4f}:end={b - 0.002:.4f},setpts=PTS-STARTPTS,split=2[vf][vs];"
              f"[vf]crop={fw}:{fh}:{fx}:{fy},crop={fcw}:{fch}:{fcx}:{fcy},scale={face_out_w}:{face_out_h}:flags=lanczos,"
              f"unsharp=5:5:0.7:5:5:0.0,eq=contrast=1.04:saturation=1.08[face];"
              f"[vs]crop={sw}:{sh}:{sx}:{sy}[screen];"
              f"[0:a]atrim=start={a:.4f}:end={b:.4f},asetpts=PTS-STARTPTS,aresample=48000,"
              f"afade=t=in:st=0:d={FADE},afade=t=out:st={max(0, L - FADE):.4f}:d={FADE}[ac]")
        names = {x: os.path.join(seg_dir, f"{x}_{k:03d}.{'wav' if x == 'audio' else 'mp4'}") for x in lists}
        run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-threads", "2", "-ss", f"{a0:.4f}",
             "-t", f"{b + 0.3:.4f}", "-i", src, "-filter_complex", fc,
             "-map", "[face]", *enc, "-crf", "16", "-an", names["face"],
             "-map", "[screen]", *enc, "-crf", "18", "-an", names["screen"],
             "-map", "[ac]", "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "1", names["audio"]])
        for x in lists:
            lists[x].append(names[x])
    for x, out in (("face", "face.mp4"), ("screen", "screen.mp4"), ("audio", "audio_raw.wav")):
        lf = os.path.join(seg_dir, f"{x}.txt")
        with open(lf, "w") as f:
            f.writelines(f"file '{n}'\n" for n in lists[x])
        run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lf,
             "-c", "copy", os.path.join(work, out)])
    shutil.rmtree(seg_dir, ignore_errors=True)
    log(f"cut {len(tl.segs)} ranges (segmented) in {time.time() - t0:.1f}s")
    loudnorm(spec, work)
    return face_out_w, face_out_h, sw, sh


def loudnorm(spec, work):
    # two-pass loudness normalisation to about -14 LUFS
    target = spec.get("loudness", -14)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", os.path.join(work, "audio_raw.wav"), "-af",
                        f"loudnorm=I={target}:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    js = r.stderr[r.stderr.rfind("{"): r.stderr.rfind("}") + 1]
    m = json.loads(js)
    af = (f"loudnorm=I={target}:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,"
          f"aresample=48000")
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", os.path.join(work, "audio_raw.wav"), "-af", af,
         "-ac", "2", "-c:a", "pcm_s16le", os.path.join(work, "audio.wav")])
    log(f"loudness: input {m['input_i']} LUFS -> target {target} LUFS")


def cut_media(spec, tl, src, work, src_info):
    if spec.get("cutMode") == "segmented" or (spec.get("cutMode") != "single" and len(tl.segs) > 20):
        return cut_media_segmented(spec, tl, src, work)
    lay = spec.get("sourceLayout", {})
    sx, sy, sw, sh = lay.get("screen", [0, 0, 1470, 956])
    fx, fy, fw, fh = lay.get("face", [1470, 0, 320, 180])
    # crop away the zoom name label at the bottom of the tile
    fcx, fcy, fcw, fch = lay.get("faceCrop", [0, 0, 320, 146])
    face_out_w = int(lay.get("faceUpscaleWidth", 1440))
    face_out_h = int(round(face_out_w * fch / fcw / 2) * 2)
    # group ranges that are close together into one input (fewer decoders, accurate trims).
    # Groups span at most ~25 s: every trim of one input buffers raw frames until concat reaches it,
    # and long groups (70 s+) were OOM-killed on this shared box.
    groups = []
    for sg in tl.segs:
        if groups and sg["a"] >= groups[-1]["a0"] and sg["b"] - groups[-1]["a0"] < 25 and sg["a"] >= groups[-1]["segs"][-1]["b"] - 1e-6:
            groups[-1]["segs"].append(sg)
            groups[-1]["b1"] = sg["b"]
        else:
            groups.append({"a0": sg["a"], "b1": sg["b"], "segs": [sg]})
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-threads", "2"]
    for g in groups:
        cmd += ["-ss", f"{g['a0']:.4f}", "-t", f"{g['b1'] - g['a0'] + 0.2:.4f}", "-i", src]
    fc = []
    labels = []
    k = 0
    for gi, g in enumerate(groups):
        for sg in g["segs"]:
            a = sg["a"] - g["a0"]
            b = sg["b"] - g["a0"]
            L = b - a
            # fps first: constant 30 fps grid even if the recording is VFR; ranges are on the same grid
            fc.append(f"[{gi}:v]fps=30,trim=start={a - 0.002:.4f}:end={b - 0.002:.4f},setpts=PTS-STARTPTS[v{k}]")
            fc.append(f"[{gi}:a]atrim=start={a:.4f}:end={b:.4f},asetpts=PTS-STARTPTS,aresample=48000,"
                      f"afade=t=in:st=0:d={FADE},afade=t=out:st={max(0, L - FADE):.4f}:d={FADE}[a{k}]")
            labels.append(f"[v{k}][a{k}]")
            k += 1
    fc.append(f"{''.join(labels)}concat=n={k}:v=1:a=1[vc][ac]")
    fc.append("[vc]split=2[vf][vs]")
    fc.append(f"[vf]crop={fw}:{fh}:{fx}:{fy},crop={fcw}:{fch}:{fcx}:{fcy},"
              f"scale={face_out_w}:{face_out_h}:flags=lanczos,unsharp=5:5:0.7:5:5:0.0,eq=contrast=1.04:saturation=1.08[face]")
    fc.append(f"[vs]crop={sw}:{sh}:{sx}:{sy}[screen]")
    enc = ["-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-g", "15", "-bf", "0"]
    cmd += ["-filter_complex", ";".join(fc),
            "-map", "[face]", *enc, "-crf", "16", "-an", os.path.join(work, "face.mp4"),
            "-map", "[screen]", *enc, "-crf", "18", "-an", os.path.join(work, "screen.mp4"),
            "-map", "[ac]", "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "1", os.path.join(work, "audio_raw.wav")]
    t0 = time.time()
    run(cmd)
    log(f"cut {k} ranges in {time.time() - t0:.1f}s")
    # two-pass loudness normalisation to about -14 LUFS
    target = spec.get("loudness", -14)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", os.path.join(work, "audio_raw.wav"), "-af",
                        f"loudnorm=I={target}:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    js = r.stderr[r.stderr.rfind("{"): r.stderr.rfind("}") + 1]
    m = json.loads(js)
    af = (f"loudnorm=I={target}:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,"
          f"aresample=48000")
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", os.path.join(work, "audio_raw.wav"), "-af", af,
         "-ac", "2", "-c:a", "pcm_s16le", os.path.join(work, "audio.wav")])
    log(f"loudness: input {m['input_i']} LUFS -> target {target} LUFS")
    return face_out_w, face_out_h, sw, sh


def face_still(spec, src, t, out, w_out):
    lay = spec.get("sourceLayout", {})
    fx, fy, fw, fh = lay.get("face", [1470, 0, 320, 180])
    fcx, fcy, fcw, fch = lay.get("faceCrop", [0, 0, 320, 146])
    h_out = int(round(w_out * fch / fcw / 2) * 2)
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{t:.3f}", "-i", src, "-frames:v", "1", "-vf",
         f"crop={fw}:{fh}:{fx}:{fy},crop={fcw}:{fch}:{fcx}:{fcy},scale={w_out}:{h_out}:flags=lanczos,"
         f"unsharp=7:7:0.9,eq=contrast=1.05:saturation=1.1", out])


def face_still_native(src, t, crop, out):
    """One frame of the speaker file at native crop size. No tile upscale."""
    x, y, w, h = crop
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{max(0.0, t):.3f}", "-i", src,
         "-frames:v", "1", "-vf", f"crop={w}:{h}:{x}:{y}", out])


def cut_media_separate(spec, tl, ref, plan, work, geom):
    """Face from the speaker file, screen from the shared-screen file, audio from the reference.

    Ranges are on the reference clock. file_time = reference_time - offset.
    The face crop is native pixels (no lanczos upscale, no unsharp).
    """
    x, y, w, h = geom["crop"]
    sw, sh = geom["screenSize"]
    screen_vf = geom["screenVf"]
    face_off = float(plan["faceOffset"])
    screen_off = float(plan["screenOffset"])
    seg_dir = os.path.join(work, "segs")
    os.makedirs(seg_dir, exist_ok=True)
    enc = ["-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-g", "15", "-bf", "0"]
    lists = {"face": [], "screen": [], "audio": []}
    t0 = time.time()
    warned_pad = False
    for k, sg in enumerate(tl.segs):
        fa, fb, fpad = video_window(sg["a"], sg["b"], face_off)
        sa, sb, spad = video_window(sg["a"], sg["b"], screen_off)
        if (fpad > 0.02 or spad > 0.02) and not warned_pad:
            log(f"sync pad: face {fpad:.3f}s, screen {spad:.3f}s at the start of a range (file begins later)")
            warned_pad = True
        f0 = max(0.0, fa - 1.0)
        fia, fib = fa - f0, fb - f0
        s0 = max(0.0, sa - 1.0)
        sia, sib = sa - s0, sb - s0
        r0 = max(0.0, sg["a"] - 1.0)
        ria, rib = sg["a"] - r0, sg["b"] - r0
        L = rib - ria
        fpad_f = f",tpad=start_duration={fpad:.4f}:start_mode=clone" if fpad > 0.001 else ""
        spad_f = f",tpad=start_duration={spad:.4f}:start_mode=clone" if spad > 0.001 else ""
        fc = (
            f"[0:v]fps=30,trim=start={fia - 0.002:.4f}:end={fib - 0.002:.4f},setpts=PTS-STARTPTS{fpad_f},"
            f"crop={w}:{h}:{x}:{y},setsar=1[face];"
            f"[1:v]fps=30,trim=start={sia - 0.002:.4f}:end={sib - 0.002:.4f},setpts=PTS-STARTPTS{spad_f},"
            f"{screen_vf}[screen];"
            f"[2:a]atrim=start={ria:.4f}:end={rib:.4f},asetpts=PTS-STARTPTS,aresample=48000,"
            f"afade=t=in:st=0:d={FADE},afade=t=out:st={max(0, L - FADE):.4f}:d={FADE}[ac]"
        )
        names = {n: os.path.join(seg_dir, f"{n}_{k:03d}.{'wav' if n == 'audio' else 'mp4'}") for n in lists}
        run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-threads", "2",
             "-ss", f"{f0:.4f}", "-t", f"{fib + 0.35:.4f}", "-i", plan["face"],
             "-ss", f"{s0:.4f}", "-t", f"{sib + 0.35:.4f}", "-i", plan["screen"],
             "-ss", f"{r0:.4f}", "-t", f"{rib + 0.35:.4f}", "-i", ref,
             "-filter_complex", fc,
             "-map", "[face]", *enc, "-crf", "16", "-an", names["face"],
             "-map", "[screen]", *enc, "-crf", "18", "-an", names["screen"],
             "-map", "[ac]", "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "1", names["audio"]])
        for n in lists:
            lists[n].append(names[n])
    for n, out in (("face", "face.mp4"), ("screen", "screen.mp4"), ("audio", "audio_raw.wav")):
        lf = os.path.join(seg_dir, f"{n}.txt")
        with open(lf, "w") as f:
            f.writelines(f"file '{p}'\n" for p in lists[n])
        run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lf,
             "-c", "copy", os.path.join(work, out)])
    shutil.rmtree(seg_dir, ignore_errors=True)
    log(f"cut {len(tl.segs)} ranges from separate speaker/screen files in {time.time() - t0:.1f}s")
    loudnorm(spec, work)
    return w, h, sw, sh


# ----------------------------------------------------------------------------- props
def style_for(spec):
    reel = spec["type"] == "reel"
    st = {
        "accent": "#FFD400", "good": "#22C55E", "bad": "#EF4444", "bg": "#0d0d0d",
        "captionUppercase": True if reel else False,
        "captionSize": 74 if reel else 56,
        "captionMaxWords": 3 if reel else 5,
        "captionMaxChars": 16 if reel else 30,
        "sfxVolume": 0.32,
        "faceCenter": [0.5, 0.5],
        "faceFrameZoom": 1,
        "brandName": "Amit Patel",
    }
    st.update(spec.get("style", {}))
    return st


ITEM_KEYS = ("items",)


def map_beat(b, tl, content_end):
    s = tl.map(ts(b["t"]), "next")
    if s is None:
        return None
    if "end" in b:
        e = tl.map(ts(b["end"]), "prev")
    else:
        e = s + float(b.get("dur", 1.4))
    if e is None or e <= s + 0.25:
        e = s + float(b.get("dur", 1.2))
    e = min(e, content_end)
    out = {k: v for k, v in b.items() if k not in ("t", "end", "dur")}
    out["s"] = round(s, 3)
    out["e"] = round(e, 3)
    for key in ("items",):
        if key in b:
            out[key] = [dict(it, t=round(tl.map(ts(it["t"]), "next"), 3)) if "t" in it else dict(it) for it in b[key]]
    for side in ("left", "right"):
        if side in b:
            out[side] = dict(b[side])
            out[side]["items"] = [dict(it, t=round(tl.map(ts(it["t"]), "next"), 3)) if "t" in it else dict(it)
                                  for it in b[side].get("items", [])]
    if "times" in b:
        out["times"] = [round(tl.map(ts(x), "next"), 3) for x in b["times"]]
    return out


def build_props(spec, tl, media, fps_out=30):
    content = tl.duration
    total = content
    props = {"id": spec["id"], "type": spec["type"], "fps": fps_out,
             "width": 1080 if spec["type"] == "reel" else 1920,
             "height": 1920 if spec["type"] == "reel" else 1080,
             "contentDuration": round(content, 3), "media": media, "style": style_for(spec)}
    props["words"] = tl.map_words(spec.get("words", []))
    props["cuts"] = [round(s["o"], 3) for s in tl.segs[1:]]
    beats = []
    for b in spec.get("beats", []):
        mb = map_beat(b, tl, content)
        if mb:
            beats.append(mb)
        else:
            log(f"warning: beat at {b['t']} is outside the kept ranges, dropped")
    props["beats"] = sorted(beats, key=lambda x: x["s"])
    layouts = []
    for l in spec.get("layouts", []):
        s = tl.map(ts(l["t"]), "next")
        if s is None:
            continue
        d = {k: v for k, v in l.items() if k not in ("t", "end")}
        d["s"] = round(s, 3)
        if "end" in l:
            d["e"] = round(tl.map(ts(l["end"]), "prev"), 3)
        layouts.append(d)
    props["layouts"] = layouts
    if "hook" in spec:
        h = dict(spec["hook"])
        h.setdefault("duration", 3.0)
        props["hook"] = h
    msegs = [sg for sg in tl.segs if sg["kind"] == "montage"]
    if msegs:
        hm = spec.get("hookMontage", {})
        mstart = msegs[0]["o"]
        mend = msegs[-1]["o"] + msegs[-1]["b"] - msegs[-1]["a"]
        props["montage"] = {"start": round(mstart, 3), "end": round(mend, 3), "label": hm.get("label", "COMING UP")}
        if hm.get("title"):
            props["montage"]["title"] = hm["title"]
        # optional layout(s) while the teaser plays: hookMontage.layout = "face" | {...} | [per range]
        ml = hm.get("layout")
        if ml:
            per = ml if isinstance(ml, list) else [ml] * len(msegs)
            for sg, l in zip(msegs, per):
                d = {"layout": l} if isinstance(l, str) else dict(l)
                d["s"] = round(sg["o"], 3)
                d["e"] = round(sg["o"] + sg["b"] - sg["a"], 3)
                props["layouts"].append(d)
            props["layouts"].sort(key=lambda d: d["s"])
    if "cta" in spec:
        c = dict(spec["cta"])
        c.setdefault("duration", 3.0)
        c.setdefault("mode", "append")
        if c["mode"] == "append":
            c["start"] = round(content, 3)
            total += c["duration"]
        else:
            c["start"] = round(content - c["duration"], 3)
        props["cta"] = c
    if spec["type"] == "long":
        if "chapters" in spec:
            props["chapters"] = [dict({k: v for k, v in c.items() if k != "t"}, s=round(tl.map(ts(c["t"]), "next"), 3))
                                 for c in spec["chapters"]]
        if "lowerThird" in spec:
            lt = dict(spec["lowerThird"])
            lt["s"] = round(tl.map(ts(lt.pop("t")), "next") if "t" in lt else (props.get("montage", {}).get("end", 0) + 1.0), 3)
            props["lowerThird"] = lt
        es = dict(spec.get("endScreen", {}))
        es.setdefault("duration", 8.0)
        es["start"] = round(total, 3)
        total += es["duration"]
        props["endScreen"] = es
    if "thumbnail" in spec:
        props["thumbnail"] = {k: v for k, v in spec["thumbnail"].items() if k != "t"}
    if "cover" in spec:
        props["cover"] = {k: v for k, v in spec["cover"].items() if k != "t"}
    elif "thumbnail" in spec:
        props["cover"] = {k: v for k, v in spec["thumbnail"].items() if k not in ("t", "badge")}
    props["duration"] = round(total, 3)
    return props


def density_report(props):
    """Largest gap without a new visual event (beat or beat item, layout change, jump-cut punch)."""
    ev = {0.0, *[l["s"] for l in props["layouts"]], *props["cuts"]}
    for b in props["beats"]:
        ev.add(b["s"])
        ev.update(it["t"] for it in b.get("items", []) if "t" in it)
        ev.update(b.get("times", []))
        for side in ("left", "right"):
            ev.update(it["t"] for it in b.get(side, {}).get("items", []) if "t" in it)
    ev = sorted(ev)
    ev.append(props["contentDuration"])
    gaps = [(ev[i + 1] - ev[i], ev[i]) for i in range(len(ev) - 1)]
    worst = sorted(gaps, reverse=True)[:3]
    log(f"{len(props['beats'])} beats, {len(props['layouts'])} layout events, {len(props['cuts'])} jump cuts over "
        f"{props['contentDuration']:.1f}s -> a new visual every {props['contentDuration'] / max(1, len(ev) - 2):.2f}s")
    for g, at in worst:
        flag = "  <-- consider adding a beat" if (props["type"] == "reel" and g > 2.0) else ""
        log(f"  longest gap {g:.2f}s at edited {at:.2f}s{flag}")


def link_or_copy(src, dst):
    if os.path.exists(dst):
        os.remove(dst)
    try:
        os.link(src, dst)
    except OSError:
        shutil.copy2(src, dst)


# ----------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec")
    ap.add_argument("--prep-only", action="store_true")
    ap.add_argument("--skip-prep", action="store_true", help="reuse cut media from a previous run")
    ap.add_argument("--stills-only", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--frames", help="render only a frame range, e.g. 0-149 (writes *_partial.mp4)")
    ap.add_argument("--concurrency", default="2")
    ap.add_argument("--out-root", default=OUT_ROOT)
    a = ap.parse_args()

    spec = load_spec(a.spec)
    sid = spec["id"]
    src = spec.get("source", DEFAULT_SOURCE)
    if not os.path.exists(src):
        die(f"source not found: {src}")
    info = probe(src)
    wav = Wav(spec.get("wav", DEFAULT_WAV))

    keep = spec["keep"]
    for a_, b_ in keep:
        if b_ > info["duration"]:
            die(f"keep range {a_}-{b_} beyond source duration {info['duration']:.1f}")
    if spec.get("snapCuts", True):
        keep = snap_ranges(keep, wav)
    story = bool(spec.get("storyOrder", spec["type"] == "long"))
    keep = grid(keep, 30.0, story=story)
    if spec["type"] == "long" and spec.get("hookMontage"):
        mr = [[ts(x), ts(y)] for x, y in spec["hookMontage"]["ranges"]]
        if spec.get("snapCuts", True):
            mr = snap_ranges(mr, wav)
        spec["_montage"] = grid(mr, 30.0, story=True)
    tl = build_timeline(spec, keep)
    log(f"{sid}: {len(keep)} keep ranges, edited duration {tl.duration:.2f}s "
        f"(from {sum(b - a for a, b in spec['keep']):.2f}s requested)")

    build = os.path.join(HERE, "build", sid)
    pub = os.path.join(build, "public")
    media_dir = os.path.join(pub, "media")
    os.makedirs(media_dir, exist_ok=True)
    for sub in ("fonts", "sfx"):
        os.makedirs(os.path.join(pub, sub), exist_ok=True)
        for fn in os.listdir(os.path.join(HERE, "public", sub)):
            link_or_copy(os.path.join(HERE, "public", sub, fn), os.path.join(pub, sub, fn))

    plan = resolve_sources(spec, src)
    if plan.get("warning"):
        with open(os.path.join(build, "job_warning.txt"), "w", encoding="utf-8") as f:
            f.write(plan["warning"] + "\n")

    meta_path = os.path.join(build, "media.json")
    if a.check:
        media = {"face": "media/face.mp4", "screen": "media/screen.mp4", "audio": "media/audio.wav",
                 "faceW": 1440, "faceH": 656, "screenW": 1470, "screenH": 956, "srcScreenW": 1470, "srcScreenH": 956}
    elif a.skip_prep or a.stills_only:
        if not os.path.exists(meta_path):
            die("no previous prep found; run without --skip-prep first")
        media = json.load(open(meta_path))
    elif plan["mode"] == "separate":
        face_info = probe(plan["face"])
        screen_info = probe(plan["screen"])
        for label, inf, off in (("speaker", face_info, plan["faceOffset"]), ("screen", screen_info, plan["screenOffset"])):
            for a_, b_ in keep:
                if b_ - off > inf["duration"] + 2:
                    die(f"{label} file ends before keep range {a_:.1f}-{b_:.1f} "
                        f"(file {inf['duration']:.1f}s, offset {off:.3f}s)")
        plan = refine_offsets(plan, wav.path if wav.ok else "", keep)
        a0, b0 = keep[0]
        times = [a0 + (b0 - a0) * p - plan["faceOffset"] for p in (0.15, 0.5, 0.85)]
        box = sample_face_box(plan["face"], times, face_info["w"], face_info["h"])
        if box is None:
            log(f"face detect: no stable face in {face_info['w']}x{face_info['h']}; full-height center crop")
        else:
            log(f"face detect: {tuple(round(v) for v in box)} inside {face_info['w']}x{face_info['h']}")
        geom = face_crop.smart_face_crop(face_info["w"], face_info["h"], box, kind=spec["type"])
        sw, sh, svf = screen_geometry(screen_info, spec)
        geom["screenSize"] = (sw, sh)
        geom["screenVf"] = svf
        cw, ch = geom["crop"][2], geom["crop"][3]
        panel_w, panel_h = (1080, 1130) if spec["type"] == "reel" else (1920, 1080)
        shown = max(panel_w / cw, panel_h / ch)
        log(f"face native {face_info['w']}x{face_info['h']}, crop {cw}x{ch} (native, no tile upscale), "
            f"about {shown:.2f}x in the main face layout")
        log(f"screen file {screen_info['w']}x{screen_info['h']} used as {sw}x{sh}")
        fw, fh, sw, sh = cut_media_separate(spec, tl, src, plan, media_dir, geom)
        media = {"face": "media/face.mp4", "screen": "media/screen.mp4", "audio": "media/audio.wav",
                 "faceW": fw, "faceH": fh, "screenW": sw, "screenH": sh, "srcScreenW": sw, "srcScreenH": sh,
                 "faceSafe": geom["safe"], "faceZoomCap": geom["zoomCap"], "faceCenterAuto": geom["center"]}
        last_t = keep[-1][1] - 0.3
        face_still_native(plan["face"], last_t - plan["faceOffset"], geom["crop"], os.path.join(media_dir, "face_still.png"))
        media["faceStill"] = "media/face_still.png"
        th = spec.get("thumbnail", {})
        if "t" in th:
            face_still_native(plan["face"], ts(th["t"]) - plan["faceOffset"], geom["crop"], os.path.join(media_dir, "thumb_face.png"))
            media["thumbFace"] = "media/thumb_face.png"
        json.dump(media, open(meta_path, "w"), indent=1)
    else:
        fw, fh, sw, sh = cut_media(spec, tl, src, media_dir, info)
        media = {"face": "media/face.mp4", "screen": "media/screen.mp4", "audio": "media/audio.wav",
                 "faceW": fw, "faceH": fh, "screenW": sw, "screenH": sh, "srcScreenW": sw, "srcScreenH": sh}
        # stills: face for CTA / end screen (last kept moment) and thumbnail face
        last_t = keep[-1][1] - 0.3
        face_still(spec, src, last_t, os.path.join(media_dir, "face_still.png"), fw)
        media["faceStill"] = "media/face_still.png"
        th = spec.get("thumbnail", {})
        if "t" in th:
            face_still(spec, src, ts(th["t"]), os.path.join(media_dir, "thumb_face.png"), 2560)
            media["thumbFace"] = "media/thumb_face.png"
        json.dump(media, open(meta_path, "w"), indent=1)
    content = spec.get("sourceLayout", {}).get("content")
    if content and media.get("faceSafe"):
        content = clamp_content(content, media["screenW"], media["screenH"])
    if content:
        media["contentRect"] = content
    props = build_props(spec, tl, media)
    if media.get("faceSafe"):
        cap = media.pop("faceZoomCap", None)
        center = media.pop("faceCenterAuto", None)
        if cap:
            props["style"]["faceZoomCap"] = cap
        if center and "faceCenter" not in (spec.get("style") or {}):
            props["style"]["faceCenter"] = center
    props_path = os.path.join(build, "props.json")
    json.dump(props, open(props_path, "w"), indent=1, ensure_ascii=False)
    log(f"props -> {props_path} (total {props['duration']:.2f}s)")
    density_report(props)
    if a.check or a.prep_only:
        return

    kind_dir = "reels" if spec["type"] == "reel" else "youtube"
    os.makedirs(os.path.join(a.out_root, kind_dir), exist_ok=True)
    os.makedirs(os.path.join(a.out_root, "thumbnails"), exist_ok=True)
    cmd = ["node", os.path.join(HERE, "render.mjs"), "--props", props_path, "--public", pub, "--concurrency", a.concurrency]
    if spec["type"] == "reel":
        # 1080x1920, CRF 15, AAC 256k. High enough that YouTube and Instagram
        # re-encode still have detail (YouTube's 1080p upload guide is 8 Mbps;
        # Instagram caps uploads at 25 Mbps).
        cmd += ["--crf", "15", "--jpeg-quality", "100", "--audio-bitrate", "256k"]
    else:
        cmd += ["--crf", "16", "--jpeg-quality", "100", "--audio-bitrate", "192k"]
    if not a.stills_only:
        out = os.path.join(a.out_root, kind_dir, f"{sid}{'_partial' if a.frames else ''}.mp4")
        cmd += ["--out", out]
        if a.frames:
            cmd += ["--frames", a.frames]
    if not a.frames:
        if spec["type"] == "reel":
            cmd += ["--still", os.path.join(a.out_root, "thumbnails", f"{sid}.png"), "--still-comp", "Cover"]
        else:
            cmd += ["--still", os.path.join(a.out_root, "thumbnails", f"{sid}.png"), "--still-comp", "Thumbnail"]
    t0 = time.time()
    r = subprocess.run(cmd, cwd=HERE)
    if r.returncode != 0:
        die("render failed")
    log(f"done in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
