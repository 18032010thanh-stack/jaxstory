#!/usr/bin/env bash
# Show one reference still per shot alongside the original JAX rehearsal.
set -euo pipefail
output=out/chair-show
ffmpeg -v error -filter_complex_threads 2 \
  -loop 1 -framerate 12 -t 3 -i handoff/source/overview/625.png \
  -loop 1 -framerate 12 -t 4 -i handoff/source/overview/250.png \
  -loop 1 -framerate 12 -t 4 -i handoff/source/overview/616.png \
  -i "$output/chair-show.mp4" \
  -filter_complex '
[0:v]scale=480:270,setsar=1[a];
[1:v]scale=480:270,setsar=1[b];
[2:v]scale=480:270,setsar=1[c];
[a][b][c]concat=n=3:v=1:a=0[ref];
[3:v]scale=480:270,setsar=1[jax];
[ref][jax]hstack=shortest=1,pad=960:310:0:40:color=0x121c26,
drawtext=font=DejaVuSans:text=SOURCE STILL:x=18:y=10:fontcolor=white:fontsize=19,
drawtext=font=DejaVuSans:text=JAX REHEARSAL:x=498:y=10:fontcolor=white:fontsize=19' \
  -an -c:v libx264 -threads 2 -pix_fmt yuv420p -crf 19 -movflags +faststart "$output/compare.mp4"
