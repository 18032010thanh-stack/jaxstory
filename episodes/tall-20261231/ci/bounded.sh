set -euo pipefail
cd "$EP_ROOT"; case "$EP_SEG-$EP_VER" in F-1|F-2) kind=F-memory;lo=146;hi=275;n=33;outstem=F_MEMORY;; G-2) kind=G-arrival;lo=2;hi=65;n=16;outstem=G_APPROACH;; *) exit 3;;esac
blender -b -t 4 --disable-autoexec --python-exit-code 1 -P code/beats.py
RETAKE="$kind" blender -b -t 4 --disable-autoexec "native/TALL_${EP_SEG}_V${EP_VER}.blend" --python-exit-code 1 -P code/bounded_retake.py
export EP_OUTPUT="$RUNNER_TEMP/shot" EP_START=$lo EP_END=$hi EP_STEP=4;mkdir -p "$EP_OUTPUT" "$RUNNER_TEMP/deliver"
xvfb-run -a blender -b -t 4 --disable-autoexec "native/bounded/$kind-V$EP_VER.blend" --python-exit-code 1 -P code/motion_review.py
f="$RUNNER_TEMP/deliver/TALL_${outstem}_V${EP_VER}_15fps.mp4"
ffmpeg -v error -framerate 15 -i "$EP_OUTPUT/%05d.png" -an -c:v libx264 -preset veryfast -threads 4 -crf 16 -pix_fmt yuv420p -movflags +faststart "$f"
ffprobe -v error -count_frames -show_entries stream=nb_read_frames,avg_frame_rate,width,height,duration -of json "$f" >"$RUNNER_TEMP/deliver/clock.json"
python3 -c 'import sys,json;a=json.load(open(sys.argv[1]))["streams"][0]; assert int(a["nb_read_frames"])==int(sys.argv[2]) and a["avg_frame_rate"]=="15/1"' "$RUNNER_TEMP/deliver/clock.json" "$n"
cp "$EP_OUTPUT/hashes.json" "$RUNNER_TEMP/deliver/frames.json";cd "$RUNNER_TEMP/deliver";sha256sum *.mp4 >pictures.sha256
