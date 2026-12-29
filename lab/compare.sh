#!/bin/bash
# Input: folder of silent reference frames at 12 fps starting at second 10, numbered 000..092, then acting.mp4
set -eu
ffmpeg -y -v error -threads 2 -framerate 12 -i "$1/%03d.png" -i "$2" -filter_complex "
[0:v]scale=640:360:flags=lanczos,setsar=1[l];
[1:v]scale=640:360,setsar=1[r];
[l][r]hstack=inputs=2:shortest=1,pad=1280:420:0:60:color=0x111b29,
drawbox=x=639:y=60:w=2:h=360:color=0x111b29:t=fill,
drawtext=font=DejaVuSans:text='GỐC    /    00\:10 – 00\:17.75':x=22:y=18:fontsize=21:fontcolor=white,
drawtext=font=DejaVuSans:text='${JAX_LABEL:-JAX}    /    DIỄN XUẤT TRÊN NỀN TRỐNG':x=663:y=18:fontsize=21:fontcolor=0x8ce9d4" -an -frames:v 93 -r 12 -threads 2 -pix_fmt yuv420p -crf 15 -movflags faststart "$3"
