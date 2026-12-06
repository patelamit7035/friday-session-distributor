#!/usr/bin/env python3
"""Members version of a Friday Mastermind as ONE video for the FunnelOS course.

Rule from Amit: the FunnelOS course gets exactly one video per Friday session, never
several parts. Topics become chapters: a 4 s title card inside the video and a timestamp
list in the lesson description (like YouTube chapters).

Steps:
  1. make_parts.py cuts each topic (long silences shortened, title card) into OUT/_chapters/.
  2. The chapters are joined and encoded in 2 passes to fit under --max-mb (vault limit 100 MB).
  3. Writes OUT/full.mp4, OUT/chapters.txt (timestamps for the description) and OUT/full.json.

Usage:
  python3 members/make_full.py sessions/<date>/parts.json --src RAW.mp4 --wav RAW.wav --out OUTDIR
Re-running resumes: finished chapter files and a finished full.mp4 are kept.
"""
import argparse, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def dur(f):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", f]).strip())


def stamp(s):
    s = int(round(s))
    h, m, sec = s // 3600, s % 3600 // 60, s % 60
    return f"{h}:{m:02d}:{sec:02d}" if h else f"{m:02d}:{sec:02d}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("parts")
    ap.add_argument("--src", required=True)
    ap.add_argument("--wav", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--max-mb", type=float, default=95, help="final size in MB (1e6 bytes)")
    ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--fps", type=int, default=10)
    a = ap.parse_args()
    cfg = json.load(open(a.parts))
    chdir = os.path.join(a.out, "_chapters")
    os.makedirs(chdir, exist_ok=True)
    # 1. chapter files at good quality (each well under the per-file cap of make_parts)
    subprocess.run([sys.executable, os.path.join(HERE, "make_parts.py"), a.parts, "--src", a.src,
                    "--wav", a.wav, "--out", chdir, "--max-mb", "400"], check=True)
    files = [os.path.join(chdir, f"part{p['id']}.mp4") for p in cfg["parts"]]
    # chapters list
    t, lines = 0.0, []
    for p, f in zip(cfg["parts"], files):
        lines.append(f"{stamp(t)} {p['title']}")
        t += dur(f)
    total = t
    open(os.path.join(a.out, "chapters.txt"), "w").write("\n".join(lines) + "\n")
    out = os.path.join(a.out, "full.mp4")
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
    json.dump({"date": cfg.get("date"), "duration_sec": round(dur(out)), "mb": round(mb, 1),
               "chapters": lines}, open(os.path.join(a.out, "full.json"), "w"), indent=1, ensure_ascii=False)
    print(f"full.mp4 {mb:.1f} MB, {stamp(dur(out))}")
    print("\n".join(lines))
    if mb > 99:
        sys.exit("full.mp4 is over the vault limit; re-run with a lower --max-mb")


if __name__ == "__main__":
    main()
