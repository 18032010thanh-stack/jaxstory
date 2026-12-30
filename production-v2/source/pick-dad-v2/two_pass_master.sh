#!/bin/bash
set -euo pipefail
D="$(dirname "$0")/../work/audio"
INPUT="$D/PD_original_picture_sync_mix.wav"
OUT="$D/Pick_Dad_V2_original_master.wav"
p="$D/loud_first.json"
ffmpeg -hide_banner -nostats -threads 1 -i "$INPUT" -af "loudnorm=I=-17:TP=-1.65:LRA=7:print_format=json" -f null - 2>&1 | awk '/^\{/{a=1}a; /^\}/{exit}' > "$p"
af=$(python - "$p" <<'PY'
import json,sys
a=json.load(open(sys.argv[1]))
formal={"measured_I":"input_i","measured_TP":"input_tp","measured_LRA":"input_lra","measured_thresh":"input_thresh","offset":"target_offset"}
print('loudnorm=I=-17:TP=-1.65:LRA=7:'+':'.join(k+'='+a[v] for k,v in formal.items())+':linear=true,aresample=48000')
PY
)
ffmpeg -hide_banner -loglevel error -y -threads 1 -i "$INPUT" -af "$af" -c:a pcm_s16le -ac 2 -ar 48000 "$OUT"
ffmpeg -hide_banner -nostats -threads 1 -i "$OUT" -af ebur128=peak=true -f null - 2> "$D/exact_master_ebur128.txt"
ffprobe -v error -show_streams -of json "$OUT" > "$D/exact_master_ffprobe.json"
