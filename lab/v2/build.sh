#!/usr/bin/env bash
set -euo pipefail
mode=$(cat lab/v2/request.txt)
case "$mode" in
  preview|render) ;;
  *) exit 2 ;;
esac
gate=VISUAL_REVIEW/validate_visual.py
python3 ACTING_SYSTEM/validate_acting.py lab/v2/plan.json
/usr/bin/python3 "$gate" dinner-v2 "$mode"
mkdir -p frames out/face out/study
unzip -q -o handoff/face/Rbx*.zip -d out/face
unzip -q -o handoff/face/exporter*.zip -d out/face
mapfile -t keys < <(python3 -c 'import json; print(*json.load(open("VISUAL_REVIEW/plans/dinner-v2.json"))["frames"],sep="\n")')
if [[ "$mode" == preview ]]; then
  ids=("${keys[@]#*-}")
else
  mapfile -t ids < <(seq 0 92)
fi
xvfb-run -a blender -b -t 4 --disable-autoexec --python-exit-code 1 -P lab/v2/play.py -- "${ids[@]}"
/usr/bin/python3 lab/v2/card.py
for key in "${keys[@]}"; do cp "frames/${key#*-}.png" "out/study/$key.png"; done
/usr/bin/python3 "$gate" dinner-v2 compare out/study
if [[ "$mode" == render ]]; then
  ffmpeg -v error -framerate 12 -i frames/%03d.png -an -pix_fmt yuv420p -crf 13 -movflags faststart out/study/dinner-v2.mp4
  JAX_LABEL="JAX V2" bash lab/compare.sh handoff/source/dinner out/study/dinner-v2.mp4 out/study/compare.mp4
  for f in out/study/*.mp4; do
    test "$(ffprobe -v error -show_entries stream=nb_frames -of csv=p=0 "$f")" = 93
  done
fi
