#!/usr/bin/env bash
set -euo pipefail
SRC="$(cd "$(dirname "$0")" && pwd)"
WORK="$RUNNER_TEMP/dad-project/dad_strength"
mkdir -p "$WORK"; cd "$WORK"
B="$RUNNER_TEMP/blender-4.3.2-linux-x64/blender"
if [ ! -x "$B" ]; then
  curl --fail --location --retry 3 --max-time 240 https://download.blender.org/release/Blender4.3/blender-4.3.2-linux-x64.tar.xz -o "$RUNNER_TEMP/ds-blender.tar.xz"
  echo "4da1c956673c0485e63054e563ee69198cc8f80d8157dd7592dffc8a6a5592e6  $RUNNER_TEMP/ds-blender.tar.xz" | sha256sum -c -
  tar -xf "$RUNNER_TEMP/ds-blender.tar.xz" -C "$RUNNER_TEMP"
fi
PY="$RUNNER_TEMP/dad-python/bin/python"
if [ ! -x "$PY" ]; then python3 -m venv "$RUNNER_TEMP/dad-python"; "$PY" -m pip install --disable-pip-version-check -q 'Pillow==11.2.1'; fi
"$PY" "$SRC/bootstrap.py"
"$PY" "$SRC/atlas.py"
"$B" --disable-autoexec -b ../common/native_cast/orig/Slipper-Cast-E.blend -t 2 --python-exit-code 1 -P hydrate_blend.py -- ../common/base ../common/native_cast/face ../common/native_cast/Slipper-E-Hydrated-private.blend > hydration.log 2>&1 || { tail -18 hydration.log;exit 1; }
export DAD_VER DAD_THREADS=4 DAD_DIR="$WORK" JAX_ROOT="$WORK/../common" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4
"$B" --disable-autoexec -b ../common/native_cast/Slipper-E-Hydrated-private.blend -t 4 --python-exit-code 1 -P "$SRC/episode.py" > native.log 2>&1 || { tail -18 native.log;exit 1; }
"$B" --disable-autoexec -b "out/DAD_STRENGTH_${DAD_VER}.blend" -t 4 --python-exit-code 1 -P "$SRC/clean.py" > clean.log 2>&1 || { tail -12 clean.log;exit 1; }
"$PY" -c "import json,os;assert not json.load(open('qa/'+os.environ['DAD_VER']+'-reopen.json'))['images_error']"
export DAD_START DAD_END DAD_SAMPLES DAD_PERCENT DAD_TASK=picture DAD_DENOISE=0
"$B" --disable-autoexec -b "out/DAD_STRENGTH_${DAD_VER}.blend" -t 4 --python-exit-code 1 -P "$SRC/render.py" > picture.log 2>&1 || { tail -18 picture.log;exit 1; }
if ! command -v ffmpeg >/dev/null; then sudo apt-get update -qq && sudo apt-get install -y -qq ffmpeg >/dev/null; fi
DI="out/picture-$DAD_VER"
mkdir -p "$RUNNER_TEMP/approved_output"; O="$RUNNER_TEMP/approved_output/DAD-${DAD_VER}-${DAD_START}-${DAD_END}"
count=$((DAD_END-DAD_START+1))
ffmpeg -hide_banner -loglevel error -y -framerate 60 -start_number "$DAD_START" -i "$DI/%05d.png" -frames:v "$count" -c:v libx264 -pix_fmt yuv420p -crf 15 -preset fast -an -movflags +faststart "$O.mp4"
actual=$(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 "$O.mp4");[ "$actual" = "$count" ]
cp "$DI/receipt.jsonl" "$O-frames.jsonl";sha256sum "$O.mp4" | awk '{print $1}' > "$O-sha256.txt"
echo "Rendered $count genuine new frames on standard runner. No raw inputs in artifact."
