#!/usr/bin/env bash
# Synthesise the royalty-free SFX kit into public/sfx with ffmpeg only (no samples, no network).
set -euo pipefail
OUT="$(cd "$(dirname "$0")/.." && pwd)/public/sfx"; mkdir -p "$OUT"
S=48000
gen() { # name duration expr [extra filters]
  ffmpeg -loglevel error -y -f lavfi -i "aevalsrc='$3':s=$S:d=$2" -af "${4:-anull},loudnorm=I=-16:TP=-3,aformat=sample_fmts=s16:channel_layouts=stereo" -ar $S "$OUT/$1.wav"
}
gen pop    0.14 "0.9*sin(2*PI*(700*t-2200*t*t))*exp(-t*38)"
gen tick   0.05 "0.8*sin(2*PI*2400*t)*exp(-t*160)"
gen click  0.04 "0.7*(random(0)*2-1)*exp(-t*300)" "highpass=f=1500"
gen ding   0.9  "0.5*sin(2*PI*1320*t)*exp(-t*5)+0.3*sin(2*PI*1980*t)*exp(-t*7)+0.15*sin(2*PI*2640*t)*exp(-t*9)"
gen coin   0.5  "0.5*sin(2*PI*1975*t)*exp(-t*14)*lt(t,0.07)+0.55*sin(2*PI*2637*(t))*exp(-(t-0.07)*7)*gte(t,0.07)"
gen hit    0.7  "0.95*sin(2*PI*(70*t-25*t*t))*exp(-t*6)+0.4*(random(0)*2-1)*exp(-t*35)" "lowpass=f=900"
gen whoosh 0.45 "(random(0)*2-1)*pow(sin(PI*t/0.45),3)" "highpass=f=500,lowpass=f=5000,bandpass=f=1800:width_type=o:w=2"
gen swoosh 0.30 "(random(0)*2-1)*pow(sin(PI*pow(t/0.30,0.6)),2)" "highpass=f=1200,lowpass=f=8000"
gen riser  0.8  "(random(0)*2-1)*pow(t/0.8,2)*(1-pow(t/0.8,12))" "highpass=f=900"
gen buzz   0.32 "0.6*(gt(sin(2*PI*160*t),0)*2-1)*(0.6+0.4*sin(2*PI*18*t))*exp(-t*3)" "lowpass=f=2200"
gen bubble 0.18 "0.8*sin(2*PI*(300*t+3000*t*t))*exp(-t*22)"
ls -la "$OUT"
