set -eu;cd "$EP_ROOT";export EP_SEG=C
blender -b -t 4 --disable-autoexec --python-exit-code 1 -P code/beats.py
export EP_OUTPUT="$RUNNER_TEMP/curb" EP_START=257 EP_END=315 EP_STEP=4;mkdir -p "$EP_OUTPUT" "$RUNNER_TEMP/deliver"
xvfb-run -a blender -b -t 4 --disable-autoexec "native/TALL_C_V${EP_VER}.blend" --python-exit-code 1 -P code/motion_review.py
f="$RUNNER_TEMP/deliver/TALL_C_CURB_V${EP_VER}_15fps.mp4"
ffmpeg -hide_banner -loglevel error -framerate 15 -i "$EP_OUTPUT/%05d.png" -c:v libx264 -threads 4 -pix_fmt yuv420p -crf 16 -preset veryfast -movflags +faststart "$f"
ffprobe -v error -count_frames -show_entries stream=width,height,avg_frame_rate,nb_read_frames,duration -of json "$f" > "$RUNNER_TEMP/deliver/C-curb-clock.json"
cp "$EP_OUTPUT/hashes.json" "$RUNNER_TEMP/deliver/C-curb-frames.json"
python3 -c 'import json,sys;j=json.load(open(sys.argv[1]))["streams"][0];assert int(j["nb_read_frames"])==15 and j["avg_frame_rate"]=="15/1"' "$RUNNER_TEMP/deliver/C-curb-clock.json"
