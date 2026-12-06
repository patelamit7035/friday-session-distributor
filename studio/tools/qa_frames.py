#!/usr/bin/env python3
"""QA helper: extract frames at edited times, make a contact sheet, and print which caption
word should be active at each time (from props.json) to spot caption/voice drift.

Usage: python3 tools/qa_frames.py build/<id>/props.json video.mp4 OUTDIR t1 t2 ...
"""
import json, os, subprocess, sys

props, video, out = sys.argv[1], sys.argv[2], sys.argv[3]
times = [float(x) for x in sys.argv[4:]]
p = json.load(open(props))
os.makedirs(out, exist_ok=True)
files = []
for t in times:
    f = os.path.join(out, f"qa_{t:06.2f}.png")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{t:.3f}", "-i", video, "-frames:v", "1", f], check=True)
    files.append(f)
    w = [x for x in p["words"] if x["s"] - 0.02 <= t]
    cur = w[-1] if w else None
    beats = [f"{b['type']}" for b in p["beats"] if b["s"] <= t < b["e"]]
    print(f"t={t:6.2f}  word={cur['t'] if cur else '-':<12} ({cur['s'] if cur else 0:.2f}-{cur['e'] if cur else 0:.2f})  beats={beats}")
inputs = []
for f in files:
    inputs += ["-i", f]
n = len(files)
cols = min(5, n)
ch = int(360 * p["height"] / p["width"])
rows = (n + cols - 1) // cols
fc = "".join(f"[{i}]scale=360:-1[s{i}];" for i in range(n))
fc += "".join(f"[s{i}]" for i in range(n)) + f"xstack=inputs={n}:layout=" + "|".join(
    f"{(i % cols) * 360}_{(i // cols) * ch}" for i in range(n)) + ":fill=black"
if n > 1:
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *inputs, "-filter_complex", fc, os.path.join(out, "sheet.png")], check=True)
