set -eu
cd "$EP_ROOT"
mkdir -p "$RUNNER_TEMP/deliver" "$RUNNER_TEMP/parts"
for seg in $(echo "$EP_GROUP" | sed 's/./& /g'); do
 case $seg in A) offset=0;;B) offset=383;;C) offset=644;;D) offset=959;;E) offset=1256;;F) offset=1463;;G) offset=2255;;H) offset=2476;;esac
 export EP_SEG=$seg
 if [ "$seg" = A ];then p=code/episode.py;else p=code/beats.py;fi
 blender -b -t 4 --disable-autoexec --python-exit-code 1 -P "$p"
 out="$RUNNER_TEMP/parts/$seg"; mkdir -p "$out"
 export EP_OUTPUT="$out" EP_START=$((1+((EP_STEP-(offset%EP_STEP))%EP_STEP)))
 xvfb-run -a blender -b -t 4 --disable-autoexec "native/TALL_${seg}_V${EP_VER}.blend" --python-exit-code 1 -P code/motion_review.py
 fps=$((60/EP_STEP));dest="$RUNNER_TEMP/deliver/TALL_${seg}_V${EP_VER}_${fps}fps.mp4"
 ffmpeg -hide_banner -loglevel error -framerate "$fps" -i "$out/%05d.png" -c:v libx264 -threads 4 -pix_fmt yuv420p -crf 16 -preset veryfast -movflags +faststart "$dest"
 cp "$out/hashes.json" "$RUNNER_TEMP/deliver/${seg}-frames.json"
 ffprobe -v error -count_frames -show_entries stream=width,height,avg_frame_rate,nb_read_frames,duration -of json "$dest" > "$RUNNER_TEMP/deliver/${seg}-clock.json"
done
cd "$RUNNER_TEMP/deliver"
sha256sum *.mp4 > pictures.sha256
