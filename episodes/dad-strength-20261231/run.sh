#!/usr/bin/env bash
set -euo pipefail
SRC="$(cd "$(dirname "$0")" && pwd)"
WORK="$RUNNER_TEMP/dad-project/dad_strength"
mkdir -p "$WORK"; cd "$WORK"
B="$RUNNER_TEMP/blender-4.3.2-linux-x64/blender"
if [ ! -x "$B" ]; then
  # All alternatives are official infrastructure-listed public Blender binary mirrors, not different program builds.
  # https://projects.blender.org/infrastructure/mirror/wiki ; exact official portable SHA remains mandatory for every host.
  ready=0
  for mirror in https://download.blender.org https://mirror.clarkson.edu/blender https://ftp.halifax.rwth-aachen.de/blender https://mirrors.ocf.berkeley.edu/blender; do
    if curl --fail --location --retry 1 --connect-timeout 18 --max-time 240 "$mirror/release/Blender4.3/blender-4.3.2-linux-x64.tar.xz" -o "$RUNNER_TEMP/ds-blender.tar.xz" && echo "4da1c956673c0485e63054e563ee69198cc8f80d8157dd7592dffc8a6a5592e6  $RUNNER_TEMP/ds-blender.tar.xz" | sha256sum -c -; then
      ready=1;break
    fi
  done
  [ "$ready" = 1 ] || { echo "No SHA-verified official Blender portable obtained"; exit 65; }
  tar -xf "$RUNNER_TEMP/ds-blender.tar.xz" -C "$RUNNER_TEMP"
fi
PY="$RUNNER_TEMP/dad-python/bin/python"
if [ ! -x "$PY" ]; then python3 -m venv "$RUNNER_TEMP/dad-python"; "$PY" -m pip install --disable-pip-version-check -q 'Pillow==11.2.1'; fi
echo "Bootstrap canonical scene inputs UTC $(date -u +%T)"; "$PY" "$SRC/bootstrap.py"
"$PY" "$SRC/atlas.py"
"$B" --disable-autoexec -b ../common/native_cast/orig/Slipper-Cast-E.blend -t 2 --python-exit-code 1 -P hydrate_blend.py -- ../common/base ../common/native_cast/face ../common/native_cast/Slipper-E-Hydrated-private.blend > hydration.log 2>&1 || { tail -18 hydration.log;exit 1; }
export DAD_VER DAD_THREADS=4 DAD_DIR="$WORK" JAX_ROOT="$WORK/../common" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4
"$B" --disable-autoexec -b ../common/native_cast/Slipper-E-Hydrated-private.blend -t 4 --python-exit-code 1 -P "$SRC/episode.py" > native.log 2>&1 || { tail -18 native.log;exit 1; }
echo "Native base built; applying scoped motion correction UTC $(date -u +%T)"
"$B" --disable-autoexec -b "out/DAD_STRENGTH_${DAD_VER}.blend" -t 4 --python-exit-code 1 -P "$SRC/contact_patch.py" > contact.log 2>&1 || { tail -16 contact.log;exit 1; }
# Bounded pond retake only. Earlier scene archives remain at exact approved native lineage.
if [ "$DAD_START" -le 1481 ] && [ "$DAD_END" -ge 1434 ]; then
  "$B" --disable-autoexec -b "out/DAD_STRENGTH_${DAD_VER}.blend" -t 4 --python-exit-code 1 -P "$SRC/pond_patch.py" > pond.log 2>&1 || { tail -12 pond.log;exit 1; }
fi
# The grounded park foliage spans the boundary of two original cuts. Everything else is the prior immutable scene.
if [ "$DAD_START" -le 607 ] && [ "$DAD_END" -ge 480 ]; then
  "$B" --disable-autoexec -b "out/DAD_STRENGTH_${DAD_VER}.blend" -t 4 --python-exit-code 1 -P "$SRC/hedge_catch_patch.py" > hedge.log 2>&1 || { tail -12 hedge.log;exit 1; }
fi
# Last original 57-frame baby purchase cut. Six leading native guards compare untouched pictures.
if [ "$DAD_START" -le 2402 ] && [ "$DAD_END" -ge 2346 ]; then
  "$B" --disable-autoexec -b "out/DAD_STRENGTH_${DAD_VER}.blend" -t 4 --python-exit-code 1 -P "$SRC/buy_bananas_patch.py" > counter.log 2>&1 || { tail -12 counter.log;exit 1; }
fi
# Only touch scoped beats. All reference and cast inputs stay transient; only numerical recipes are versioned.
if [ "$DAD_START" -le 1717 ] && [ "$DAD_END" -ge 1624 ]; then
  "$B" --disable-autoexec -b "out/DAD_STRENGTH_${DAD_VER}.blend" -t 4 --python-exit-code 1 -P "$SRC/banana_bite_patch.py" > fruit.log 2>&1 || { tail -12 fruit.log;exit 1; }
fi
if [ "$DAD_START" -le 2809 ] && [ "$DAD_END" -ge 2654 ]; then
  "$B" --disable-autoexec -b "out/DAD_STRENGTH_${DAD_VER}.blend" -t 4 --python-exit-code 1 -P "$SRC/end_shadow_patch.py" > sun.log 2>&1 || { tail -12 sun.log;exit 1; }
fi
# The final two acting cuts use the exact prior shadow native: preserve its overlap past the outside wrist reaction.
if [ "$DAD_START" -le 2653 ] && [ "$DAD_END" -ge 2557 ]; then
  "$B" --disable-autoexec -b "out/DAD_STRENGTH_${DAD_VER}.blend" -t 4 --python-exit-code 1 -P "$SRC/cartoon_rebound_patch.py" > rebound.log 2>&1 || { tail -16 rebound.log;exit 1; }
fi
"$B" --disable-autoexec -b "out/DAD_STRENGTH_${DAD_VER}.blend" -t 4 --python-exit-code 1 -P "$SRC/clean.py" > clean.log 2>&1 || { tail -12 clean.log;exit 1; }
"$PY" -c "import json,os;assert not json.load(open('qa/'+os.environ['DAD_VER']+'-reopen.json'))['images_error']"
export DAD_START DAD_END DAD_SAMPLES DAD_PERCENT DAD_TASK=picture
export DAD_DENOISE="${DAD_DENOISE:-0}" DAD_LOSSLESS="${DAD_LOSSLESS:-0}"
echo "CPUs=$DAD_THREADS native percentage=$DAD_PERCENT OIDN=$DAD_DENOISE source ordinals $DAD_START..$DAD_END UTC $(date -u +%T)"
"$B" --disable-autoexec -b "out/DAD_STRENGTH_${DAD_VER}.blend" -t 4 --python-exit-code 1 -P "$SRC/render.py" 2>&1 | tee picture.log | awk '/^FRAME-REAL/{n++;if(n==1 || n%25==0){print;fflush()}} /Traceback|Error: Python/{print;fflush()}' || { tail -18 picture.log;exit 1; }
if ! command -v ffmpeg >/dev/null; then sudo apt-get update -qq && sudo apt-get install -y -qq ffmpeg >/dev/null; fi
DI="out/picture-$DAD_VER"
mkdir -p "$RUNNER_TEMP/approved_output"; O="$RUNNER_TEMP/approved_output/DAD-${DAD_VER}-${DAD_START}-${DAD_END}"
count=$((DAD_END-DAD_START+1))
ffmpeg -hide_banner -loglevel error -y -framerate 60 -start_number "$DAD_START" -i "$DI/%05d.png" -frames:v "$count" -c:v libx264 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -crf 15 -preset fast -an -movflags +faststart "$O.mp4"
actual=$(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 "$O.mp4");[ "$actual" = "$count" ]
if [ "$DAD_LOSSLESS" = 1 ]; then
  mkdir -p "$RUNNER_TEMP/rgb_master"; R="$RUNNER_TEMP/rgb_master/$(basename "$O")"
  # Preserve actual lossless decoded RGB values for final editorial, including independent per-frame hashes.
  ffmpeg -hide_banner -loglevel error -y -framerate 60 -start_number "$DAD_START" -i "$DI/%05d.png" -frames:v "$count" -threads 2 -c:v ffv1 -level 3 -coder 1 -g 1 -pix_fmt bgr0 -an "$R-rgb.mkv"
  ffmpeg -hide_banner -loglevel error -threads 2 -i "$R-rgb.mkv" -pix_fmt rgb24 -f framemd5 "$R-ffv1-rgb-framemd5.txt"
  ffmpeg -hide_banner -loglevel error -threads 2 -framerate 60 -start_number "$DAD_START" -i "$DI/%05d.png" -frames:v "$count" -pix_fmt rgb24 -f framemd5 "$RUNNER_TEMP/original-rgb.txt"
  # Compare only decoded 128-bit checksums, not container-dependent timebase/header values.
  diff -u <(grep -v '^#' "$R-ffv1-rgb-framemd5.txt" | awk -F, '{gsub(/ /,"",$NF);print $NF}') <(grep -v '^#' "$RUNNER_TEMP/original-rgb.txt" | awk -F, '{gsub(/ /,"",$NF);print $NF}')
fi
# Cross-runner native witness. Do not put private GLBs, native or textures in an artifact/cache.
WIT=0; [ "$DAD_START" -gt 0 ] && WIT=$((DAD_START-1)); STOP=$((DAD_END+1)); [ "$STOP" -gt 2915 ] && STOP=2915
DAD_FRAMES="$WIT,$STOP" DAD_TASK=probe_adjacent "$B" --disable-autoexec -b "out/DAD_STRENGTH_${DAD_VER}.blend" -t 4 --python-exit-code 1 -P "$SRC/render.py" > witness.log 2>&1 || { tail -12 witness.log;exit 1; }
"$PY" - "$DI" "out/probe_adjacent-$DAD_VER" "$O-lineage.txt" <<'PYW'
from PIL import Image
import hashlib,sys,os
from pathlib import Path
p,peek,out=map(Path,sys.argv[1:]);a,z=int(os.environ['DAD_START']),int(os.environ['DAD_END']);rows=[]
for root,fs in [(p,[a,z]),(peek,[max(0,a-1),min(2915,z+1)])]:
 for i in fs:
  with Image.open(root/f'{i:05}.png') as im: rows.append(f'{i} '+hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()+' '+('internal' if root==p else 'adjacent'))
out.write_text('\n'.join(rows)+'\n')
PYW
cp "$DI/receipt.jsonl" "$O-frames.jsonl";sha256sum "$O.mp4" | awk '{print $1}' > "$O-sha256.txt"
echo "Rendered $count genuine new frames on standard runner. No raw inputs in artifact."
