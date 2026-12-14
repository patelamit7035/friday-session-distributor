#!/usr/bin/env python3
"""One joined video of a Zoom session, plus optional per-topic clips.

Friday Mastermind (default): exactly one video. Topics are chapters, a 4 s title
card inside the video, and a timestamp list for the lesson description.

Automated Webinar System: the same join, and --clips / --per-clip to also write
each topic as its own file under --max-mb. Title card text and file names come
from parts.json or from --card, --name and --full-name. Omit those and the
Mastermind output is unchanged: OUT/full.mp4, OUT/chapters.txt, OUT/full.json,
chapter files OUT/_chapters/partNN.mp4.

Usage:
  python3 members/make_full.py sessions/<date>/parts.json --src RAW.mp4 --wav RAW.wav --out OUTDIR
  python3 members/make_full.py sessions-aws/<date>/parts.json --src RAW.mp4 --wav RAW.wav --out OUTDIR --clips

Re-running resumes: finished chapter files, clip files and a finished joined mp4 are kept.
"""
import argparse, json, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import make_parts


def dur(f):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", f]).strip())


def stamp(s):
    s = int(round(s))
    h, m, sec = s // 3600, s % 3600 // 60, s % 60
    return f"{h}:{m:02d}:{sec:02d}" if h else f"{m:02d}:{sec:02d}"


def encode_to_fit(src, dst, max_mb, width):
    """Re-encode one clip so it lands under max_mb. Used only for per-clip delivery."""
    total = dur(src)
    abr = 48
    vbr = int(max_mb * 8e6 / 1000 / max(total, 0.1) * 0.97) - abr - 2
    if vbr < 40:
        vbr = 40
    log = dst + ".x264"
    base = ["nice", "-n", "5", "ffmpeg", "-y", "-loglevel", "error", "-i", src,
            "-vf", f"scale={width}:-2", "-c:v", "libx264", "-preset", "veryfast",
            "-b:v", f"{vbr}k", "-passlogfile", log]
    subprocess.run(base + ["-pass", "1", "-an", "-f", "mp4", "/dev/null"], check=True)
    subprocess.run(base + ["-pass", "2", "-c:a", "aac", "-b:a", f"{abr}k", "-ac", "1",
                           "-movflags", "+faststart", dst + ".tmp.mp4"], check=True)
    os.rename(dst + ".tmp.mp4", dst)
    for junk in (log + "-0.log", log + "-0.log.mbtree"):
        if os.path.exists(junk):
            os.remove(junk)


def deliver_clips(parts, chdir, outdir, name_template, max_mb, width, cfg):
    clip_dir = os.path.join(outdir, "clips")
    os.makedirs(clip_dir, exist_ok=True)
    rows = []
    for p in parts:
        stem = make_parts.stem_for(p, name_template, cfg)
        src = os.path.join(chdir, stem + ".mp4")
        dst = os.path.join(clip_dir, stem + ".mp4")
        if not os.path.exists(src):
            sys.exit(f"missing chapter {src}")
        if not os.path.exists(dst):
            if os.path.getsize(src) / 1e6 <= max_mb:
                shutil.copy2(src, dst)
            else:
                print(f"clip {p['id']} over {max_mb}MB, re-encoding", flush=True)
                encode_to_fit(src, dst, max_mb, width)
        mb = os.path.getsize(dst) / 1e6
        rows.append({"id": p["id"], "title": p["title"], "file": f"clips/{stem}.mp4",
                     "mb": round(mb, 1), "duration_sec": round(dur(dst))})
        print(f"clip {p['id']} {mb:.1f}MB", flush=True)
    return rows


def main():
    ap = argparse.ArgumentParser(description="Join topic chapters into one video. Optionally also emit each clip.")
    ap.add_argument("parts")
    ap.add_argument("--src", required=True)
    ap.add_argument("--wav", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--max-mb", type=float, default=95, help="final size in MB (1e6 bytes)")
    ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--fps", type=int, default=10)
    ap.add_argument("--card", default=None,
                    help="title card top line, passed to make_parts. Default: Mastermind line, or parts.json card")
    ap.add_argument("--name", default=None,
                    help="per-clip stem template, passed to make_parts. Default: part{id}")
    ap.add_argument("--full-name", default="full",
                    help="joined file stem, no .mp4. Default: full")
    ap.add_argument("--clips", "--per-clip", action="store_true", dest="clips",
                    help="per-clip render: also write each topic as its own mp4 under --max-mb (default off)")
    ap.add_argument("--only", action="append", default=None,
                    help="per-clip render: only this part id (repeat the flag). Default: every part")
    a = ap.parse_args()
    cfg = json.load(open(a.parts))
    parts = cfg["parts"]
    if a.only:
        want = set(a.only)
        known = {p["id"] for p in parts}
        missing = want - known
        if missing:
            sys.exit("unknown part id: " + ", ".join(sorted(missing)))
        parts = [p for p in parts if p["id"] in want]
    chdir = os.path.join(a.out, "_chapters")
    os.makedirs(chdir, exist_ok=True)
    # 1. chapter files at good quality (each well under the per-file cap of make_parts)
    cmd = [sys.executable, os.path.join(HERE, "make_parts.py"), a.parts, "--src", a.src,
           "--wav", a.wav, "--out", chdir, "--max-mb", "400"]
    if a.card:
        cmd += ["--card", a.card]
    if a.name:
        cmd += ["--name", a.name]
    for i in a.only or []:
        cmd += ["--only", i]
    subprocess.run(cmd, check=True)
    files = [os.path.join(chdir, make_parts.stem_for(p, a.name, cfg) + ".mp4") for p in parts]
    # chapters list
    t, lines = 0.0, []
    for p, f in zip(parts, files):
        lines.append(f"{stamp(t)} {p['title']}")
        t += dur(f)
    total = t
    open(os.path.join(a.out, "chapters.txt"), "w").write("\n".join(lines) + "\n")
    stem = a.full_name or "full"
    out = os.path.join(a.out, stem + ".mp4")
    if not os.path.exists(out):
        lst = os.path.join(a.out, "concat.txt")
        open(lst, "w").write("".join(f"file '{os.path.abspath(f)}'\n" for f in files))
        abr = 24
        vbr = int(a.max_mb * 8e6 / 1000 / total * 0.97) - abr - 2
        log = os.path.join(a.out, "x264pass")
        base = ["nice", "-n", "5", "ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst,
                "-vf", f"scale={a.width}:-2,fps={a.fps}", "-c:v", "libx264", "-preset", "slow",
                "-tune", "stillimage", "-b:v", f"{vbr}k", "-g", str(a.fps * 30), "-passlogfile", log]
        print(f"total {total:.0f}s, video {vbr}k + audio {abr}k", flush=True)
        subprocess.run(base + ["-pass", "1", "-an", "-f", "mp4", "/dev/null"], check=True)
        subprocess.run(base + ["-pass", "2", "-c:a", "aac", "-b:a", f"{abr}k", "-ac", "1", "-ar", "24000",
                               "-movflags", "+faststart", out + ".tmp.mp4"], check=True)
        os.rename(out + ".tmp.mp4", out)
    mb = os.path.getsize(out) / 1e6
    clip_rows = []
    if a.clips:
        clip_rows = deliver_clips(parts, chdir, a.out, a.name, a.max_mb, a.width, cfg)
    meta = {"date": cfg.get("date"), "duration_sec": round(dur(out)), "mb": round(mb, 1),
            "chapters": lines}
    if a.clips:
        meta["clips"] = clip_rows
    meta_path = os.path.join(a.out, "full.json" if stem == "full" else stem + ".json")
    json.dump(meta, open(meta_path, "w"), indent=1, ensure_ascii=False)
    print(f"{os.path.basename(out)} {mb:.1f} MB, {stamp(dur(out))}")
    print("\n".join(lines))
    if mb > 99:
        sys.exit(f"{os.path.basename(out)} is over the vault limit; re-run with a lower --max-mb")
    for row in clip_rows:
        if row["mb"] > 99:
            sys.exit(f"{row['file']} is over the vault limit; re-run with a lower --max-mb")


if __name__ == "__main__":
    main()
