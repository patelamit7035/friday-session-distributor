#!/usr/bin/env python3
"""Members edit of a Friday Mastermind: topic-wise parts, long silences shortened,
4 s title card at the start of each part, every part under ~93 MB (FunnelOS vault limit 100 MB).

Usage:
  python3 members/make_parts.py sessions/<date>/parts.json --src RAW.mp4 --wav RAW.wav --out OUTDIR

parts.json:
  {"date": "2026-12-04", "label": "4 DEC 2026",
   "parts": [{"id": "01", "title": "...", "sub": "...", "start": "00:06:30", "end": "00:15:52"}, ...]}

Finished parts are skipped, so the script can be re-run after an interruption.
Writes OUTDIR/partNN.mp4 and OUTDIR/partNN.json.
"""
import argparse, json, os, re, subprocess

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


def esc(s):
    return s.replace("\\", "").replace(":", "\\:").replace("'", "’")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("parts")
    ap.add_argument("--src", required=True)
    ap.add_argument("--wav", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--max-mb", type=float, default=93)
    a = ap.parse_args()
    cfg = json.load(open(a.parts))
    os.makedirs(a.out, exist_ok=True)
    label = cfg.get("label", cfg.get("date", ""))
    for p in cfg["parts"]:
        pid, title, sub = p["id"], p["title"], p.get("sub", "")
        out = f"{a.out}/part{pid}.mp4"
        if os.path.exists(out):
            continue
        A, B = t(p["start"]), t(p["end"])
        ks = keeps(a.wav, A, B)
        kept = sum(y - x for x, y in ks)
        dur = kept + 4
        vbr = int(min(700, (a.max_mb * 8 * 1024) / dur - 56))  # kbps video
        sel = "+".join(f"between(t,{x:.3f},{y:.3f})" for x, y in ks)
        script = f"{a.out}/part{pid}.filter"
        open(script, "w").write(
            f"[0:v]select='{sel}',setpts=N/FRAME_RATE/TB,scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2,fps=24[v];"
            f"[0:a]aselect='{sel}',asetpts=N/SR/TB[a];"
            f"color=c=0x111111:s=1280x720:d=4:r=24,"
            f"drawtext=expansion=none:fontfile={FONT}:text='FRIDAY MASTERMIND  {esc(label)}  TOPIC {int(pid)}':fontcolor=0xFFC400:fontsize=26:x=(w-tw)/2:y=210,"
            f"drawtext=expansion=none:fontfile={FONT}:text='{esc(title)}':fontcolor=white:fontsize=46:x=(w-tw)/2:y=300,"
            f"drawtext=expansion=none:fontfile={FONT2}:text='{esc(sub)}':fontcolor=0xBBBBBB:fontsize=28:x=(w-tw)/2:y=390,format=yuv420p,setsar=1[tv];"
            f"anullsrc=r=48000:cl=mono,atrim=0:4[ta];[v]setsar=1,format=yuv420p[v2];"
            f"[a]aresample=48000,aformat=channel_layouts=mono[a2];"
            f"[tv][ta][v2][a2]concat=n=2:v=1:a=1[ov][oa]")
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
        json.dump({"id": pid, "title": title, "sub": sub, "src": [p["start"], p["end"]],
                   "kept_sec": round(kept), "mb": round(sz, 1)}, open(f"{a.out}/part{pid}.json", "w"))


if __name__ == "__main__":
    main()
