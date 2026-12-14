#!/usr/bin/env python3
"""Topic cuts of a Zoom session: long silences shortened, 4 s title card, size cap.

Shared by the Friday Mastermind job and the Automated Webinar System job.
With no extra flags and no card/name/drop fields in parts.json, the output matches
the original Mastermind edit: file partNN.mp4 and top line
"FRIDAY MASTERMIND  <label>  TOPIC <n>".

Usage:
  python3 members/make_parts.py sessions/<date>/parts.json --src RAW.mp4 --wav RAW.wav --out OUTDIR
  python3 members/make_parts.py parts.json --src RAW.mp4 --wav RAW.wav --out OUTDIR \\
      --card "AUTOMATED WEBINAR SYSTEM | WEEK {week} | SESSION {session}" \\
      --name "week{week}-session{session}-part{id}" --only 01

parts.json:
  {"date": "2026-12-04", "label": "4 DEC 2026",
   "parts": [{"id": "01", "title": "...", "sub": "...", "start": "00:06:30", "end": "00:15:52"}, ...]}

Optional, ignored when absent (Mastermind files omit them):
  card          top line of the title card. Tokens: {label} {date} {week} {session} {id} {n} {title}
  week, session filled into {week} and {session}
  file          per-part output filename (stem or name.mp4)
  drop          list of [start, end] source times to cut (retakes, false starts). A top-level
                drop applies inside every part as well.

--card overrides a card in the file. --name overrides a per-part file name. --only
renders those part ids and leaves the others out. Finished parts are skipped, so a re-run
resumes. Delete a part file to cut it again. Writes OUTDIR/<stem>.mp4 and OUTDIR/<stem>.json.
"""
import argparse, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "..", "studio", "public", "fonts", "Inter-ExtraBold.otf")
FONT2 = os.path.join(HERE, "..", "studio", "public", "fonts", "Inter-Medium.otf")


def t(s):
    if isinstance(s, (int, float)):
        return float(s)
    parts = [float(x) for x in str(s).split(":")]
    v = 0.0
    for p in parts:
        v = v * 60 + p
    return v


def keeps(wav, a, b):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-ss", str(a), "-t", str(b - a), "-i", wav,
                        "-af", "silencedetect=n=-38dB:d=1.2", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r)]
    cur = 0.0
    ks = []
    for s, e in zip(st, en):
        if s + 0.35 > cur:  # keep 0.35 s padding each side of a silence
            ks.append((cur, s + 0.35))
        cur = max(cur, e - 0.35)
    ks.append((cur, b - a))
    return [(x, y) for x, y in ks if y - x > 0.15]


def subtract(spans, cuts):
    """Remove cut ranges from keep spans. Times share one clock. No cuts: same list."""
    if not cuts:
        return spans
    out = []
    for x, y in spans:
        segs = [(x, y)]
        for cs, ce in cuts:
            nxt = []
            for a, b in segs:
                if ce <= a or cs >= b:
                    nxt.append((a, b))
                    continue
                if a < cs:
                    nxt.append((a, cs))
                if ce < b:
                    nxt.append((ce, b))
            segs = nxt
        out.extend((a, b) for a, b in segs if b - a > 0.15)
    return out


def rel_cuts(raw, origin, span):
    rel = []
    for pair in raw or []:
        s, e = t(pair[0]) - origin, t(pair[1]) - origin
        if e < s:
            s, e = e, s
        s, e = max(0.0, s), min(span, e)
        if e - s > 0.05:
            rel.append((s, e))
    return rel


def esc(s):
    return s.replace("\\", "").replace(":", "\\:").replace("'", "’").replace("|", "\\|")


def default_kicker(label, pid):
    return f"FRIDAY MASTERMIND  {label}  TOPIC {int(pid)}"


def fill_card(raw, part, cfg):
    n = int(part["id"])
    repl = {
        "{label}": str(cfg.get("label", "")),
        "{date}": str(cfg.get("date", "")),
        "{week}": str(cfg.get("week", "")),
        "{session}": str(cfg.get("session", "")),
        "{id}": str(part["id"]),
        "{n}": str(n),
        "{title}": str(part.get("title", "")),
    }
    out = raw
    for k, v in repl.items():
        out = out.replace(k, v)
    return out


def kicker_for(part, cfg, cli_card):
    raw = cli_card or part.get("card") or cfg.get("card")
    if not raw:
        label = cfg.get("label", cfg.get("date", ""))
        return default_kicker(label, part["id"])
    return fill_card(raw, part, cfg)


def slug(title):
    s = re.sub(r"[^A-Za-z0-9]+", "-", title or "").strip("-").lower()
    return (s[:48] or "part")


def stem_for(part, template, cfg=None):
    """Output stem. Default part{id}, same files the Mastermind job has always written."""
    cfg = cfg or {}
    if not template and part.get("file"):
        return os.path.splitext(os.path.basename(str(part["file"])))[0]
    tmpl = template or "part{id}"
    n = int(part["id"])
    week = part.get("week", cfg.get("week", ""))
    session = part.get("session", cfg.get("session", ""))
    return (tmpl.replace("{id}", str(part["id"]))
            .replace("{n}", str(n))
            .replace("{slug}", slug(part.get("title", "")))
            .replace("{week}", str(week))
            .replace("{session}", str(session)))


def filter_graph(sel, kicker, title, sub):
    return (
        f"[0:v]select='{sel}',setpts=N/FRAME_RATE/TB,scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2,fps=24[v];"
        f"[0:a]aselect='{sel}',asetpts=N/SR/TB[a];"
        f"color=c=0x111111:s=1280x720:d=4:r=24,"
        f"drawtext=expansion=none:fontfile={FONT}:text='{esc(kicker)}':fontcolor=0xFFC400:fontsize=26:x=(w-tw)/2:y=210,"
        f"drawtext=expansion=none:fontfile={FONT}:text='{esc(title)}':fontcolor=white:fontsize=46:x=(w-tw)/2:y=300,"
        f"drawtext=expansion=none:fontfile={FONT2}:text='{esc(sub)}':fontcolor=0xBBBBBB:fontsize=28:x=(w-tw)/2:y=390,format=yuv420p,setsar=1[tv];"
        f"anullsrc=r=48000:cl=mono,atrim=0:4[ta];[v]setsar=1,format=yuv420p[v2];"
        f"[a]aresample=48000,aformat=channel_layouts=mono[a2];"
        f"[tv][ta][v2][a2]concat=n=2:v=1:a=1[ov][oa]")


def main():
    ap = argparse.ArgumentParser(description="Cut one mp4 per topic, with a title card and shortened silences.")
    ap.add_argument("parts")
    ap.add_argument("--src", required=True)
    ap.add_argument("--wav", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--max-mb", type=float, default=93)
    ap.add_argument("--card", default=None,
                    help="title card top line. Tokens: {label} {date} {week} {session} {id} {n} {title}. "
                         "Default: FRIDAY MASTERMIND  {label}  TOPIC {n}")
    ap.add_argument("--name", default=None,
                    help="output stem template. Tokens: {id} {n} {slug} {week} {session}. "
                         "Default: part{id}. Overrides a per-part file name.")
    ap.add_argument("--only", action="append", default=None,
                    help="per-clip render: only this part id (repeat the flag). Default: every part")
    a = ap.parse_args()
    cfg = json.load(open(a.parts))
    os.makedirs(a.out, exist_ok=True)
    only = set(a.only or [])
    known = {p["id"] for p in cfg["parts"]}
    missing = only - known
    if missing:
        sys.exit("unknown part id: " + ", ".join(sorted(missing)))
    shared_drop = list(cfg.get("drop") or []) + list(cfg.get("drops") or [])
    for p in cfg["parts"]:
        pid, title, sub = p["id"], p["title"], p.get("sub", "")
        if only and pid not in only:
            continue
        stem = stem_for(p, a.name, cfg)
        out = os.path.join(a.out, stem + ".mp4")
        if os.path.exists(out):
            continue
        A, B = t(p["start"]), t(p["end"])
        ks = keeps(a.wav, A, B)
        raw_drop = shared_drop + list(p.get("drop") or []) + list(p.get("drops") or [])
        cuts = rel_cuts(raw_drop, A, B - A)
        ks = subtract(ks, cuts)
        if not ks:
            print(pid, "WARNING: nothing left after cuts, skipped", flush=True)
            continue
        kicker = kicker_for(p, cfg, a.card)
        kept = sum(y - x for x, y in ks)
        dur = kept + 4
        vbr = int(min(700, (a.max_mb * 8 * 1024) / dur - 56))  # kbps video
        sel = "+".join(f"between(t,{x:.3f},{y:.3f})" for x, y in ks)
        script = os.path.join(a.out, stem + ".filter")
        open(script, "w").write(filter_graph(sel, kicker, title, sub))
        cmd = ["nice", "-n", "5", "ffmpeg", "-y", "-loglevel", "error", "-ss", str(A), "-t", str(B - A), "-i", a.src,
               "-filter_complex_script", script, "-map", "[ov]", "-map", "[oa]",
               "-c:v", "libx264", "-preset", "veryfast", "-tune", "stillimage", "-b:v", f"{vbr}k",
               "-maxrate", f"{int(vbr * 1.5)}k", "-bufsize", f"{vbr * 3}k",
               "-c:a", "aac", "-b:a", "48k", "-ac", "1", "-movflags", "+faststart", out + ".tmp.mp4"]
        print(pid, title, f"raw {B - A:.0f}s kept {kept:.0f}s vbr {vbr}k", flush=True)
        subprocess.run(cmd, check=True)
        os.rename(out + ".tmp.mp4", out)
        sz = os.path.getsize(out) / 1e6
        print(pid, "done", f"{sz:.1f}MB", flush=True)
        meta = {"id": pid, "title": title, "sub": sub, "src": [p["start"], p["end"]],
                "kept_sec": round(kept), "mb": round(sz, 1)}
        # Extra keys only when this part is not a default Mastermind cut, so a
        # default sidecar stays the same shape as before.
        if cuts:
            meta["dropped_ranges"] = len(cuts)
        default_line = default_kicker(cfg.get("label", cfg.get("date", "")), pid)
        if kicker != default_line:
            meta["card"] = kicker
        if stem != f"part{pid}":
            meta["file"] = stem + ".mp4"
        json.dump(meta, open(os.path.join(a.out, stem + ".json"), "w"))


if __name__ == "__main__":
    main()
