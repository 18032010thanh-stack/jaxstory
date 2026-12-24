#!/usr/bin/env bash
set -euo pipefail
cd out
target=Jax-EP03-V2-100-Subscribers-1080p.mp4
ffmpeg -v error -y -i picture.mp4 -i mix.flac -map 0:v -map 1:a -c:v copy -c:a aac -ar 44100 -b:a 288k -movflags +faststart \
 -metadata title='When Jax Almost Hits 100 Subscribers' \
 -metadata comment='Music: LXNGVX, Maestro Chives - Royalty Funk | Music provided by NoCopyrightSounds | https://ncs.io/royaltyfunk | 0.82x' "$target"
ffprobe -loglevel error -show_streams -show_format -of json "$target" > probe.json
ffmpeg -hide_banner -i "$target" -vn -af ebur128=peak=true -f null - 2>&1 | tail -14 > loudness.txt
ffmpeg -v error -xerror -i "$target" -f null -
python3 - <<'PY'
import json
a,b=json.load(open('probe.json'))['streams']
assert (a['width'],a['height'],a['nb_frames'],a['avg_frame_rate'],a['codec_name'])==(1080,1920,'1160','30/1','h264')
assert b['codec_name']=='aac' and b['channels']==2 and abs(float(a['duration'])-float(b['duration']))<.034
assert not json.load(open('frames.json'))['identical_pairs']
PY
sha256sum "$target" > SHA256SUMS
rm picture.mp4
