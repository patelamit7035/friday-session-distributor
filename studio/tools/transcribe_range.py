#!/usr/bin/env python3
"""Transcribe a source-time range of the 16 kHz WAV with faster-whisper.

Usage: python3 tools/transcribe_range.py START END OUT.json [--wav PATH] [--threads 2]
Writes {"start":..,"end":..,"segments":[{"s","e","t","w":[[s,e,word],..]}]} with SOURCE times.
"""
import argparse
import os, json, wave
import numpy as np
from faster_whisper import WhisperModel

ap = argparse.ArgumentParser()
ap.add_argument("start", type=float); ap.add_argument("end", type=float); ap.add_argument("out")
ap.add_argument("--wav", default=os.environ.get("SESSION_WAV", "/home/user/zoom/raw/session.wav"))
ap.add_argument("--threads", type=int, default=2)
ap.add_argument("--prompt", default="Hinglish: Claude, FunnelOS, lead, product, ads, Meta ads, webinar, funnel, automation, WhatsApp, digital product, conversion.")
a = ap.parse_args()

w = wave.open(a.wav)
sr = w.getframerate()
w.setpos(int(a.start * sr))
raw = w.readframes(int((a.end - a.start) * sr))
audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
m = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=a.threads)
segs, _ = m.transcribe(audio, language="hi", beam_size=5, vad_filter=False,
                       word_timestamps=True, initial_prompt=a.prompt)
out = []
for s in segs:
    out.append({"s": round(s.start + a.start, 2), "e": round(s.end + a.start, 2), "t": s.text.strip(),
                "w": [[round(x.start + a.start, 2), round(x.end + a.start, 2), x.word.strip()] for x in (s.words or [])]})
    print(out[-1]["s"], out[-1]["t"], flush=True)
json.dump({"start": a.start, "end": a.end, "segments": out}, open(a.out, "w"), ensure_ascii=False, indent=1)
