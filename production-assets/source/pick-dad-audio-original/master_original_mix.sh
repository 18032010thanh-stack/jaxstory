#!/bin/sh
set -eu
cd "$(dirname "$0")"
INPUT=${1:-PD_original_picture_sync_mix.wav}
OUTPUT=${2:-PD_original_picture_sync_master_regenerated.wav}
ffmpeg -hide_banner -loglevel error -y -threads 1 -i "$INPUT" -af 'loudnorm=I=-17:TP=-1.7:LRA=7:measured_I=-27.63:measured_TP=-10.18:measured_LRA=4.00:measured_thresh=-37.77:offset=0.15:linear=true,aresample=48000' -c:a pcm_s16le "$OUTPUT"
