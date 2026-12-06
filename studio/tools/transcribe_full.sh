#!/usr/bin/env bash
# Whole-session word timings in 20-minute chunks (one big run ran out of memory on 15 GB).
# Usage: tools/transcribe_full.sh SESSION.wav OUTDIR   (run from studio/)
set -euo pipefail
WAV=$1; OUT=$2; mkdir -p "$OUT"
DUR=$(python3 -c "import wave,sys;w=wave.open(sys.argv[1]);print(int(w.getnframes()/w.getframerate()))" "$WAV")
for ((s=0; s<DUR; s+=1200)); do
  e=$((s+1200)); [ $e -gt $DUR ] && e=$DUR
  f="$OUT/words_${s}.json"; [ -s "$f" ] && continue
  SESSION_WAV="$WAV" python3 tools/transcribe_range.py $s $e "$f" --threads 4
done
echo done
