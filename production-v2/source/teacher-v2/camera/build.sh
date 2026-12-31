#!/usr/bin/env bash
set -euo pipefail
test "${GITHUB_ACTIONS:-}" = true
export XDG_CACHE_HOME="$PWD/.cache"
mkdir -p scene-out
trap 'tail -30 build.log || true' ERR
echo 'Prepare the original V1 3D sets and the V2 scene motion'
sed -i 's# "$T/teacher-audio-original"##' bootstrap.sh
sed -i 's/teacher-scene11 teacher-audio-original; do/teacher-scene11; do/' hydrate.sh
timeout 480 bash bootstrap.sh >build.log 2>&1
cp camera/{lens.py,path.json,dialogue_lock.py,exterior.py,encode.py} .
sed -i '/^from v2_motion_guard/a from lens import compose' render_v2.py
sed -i '/^  ca0,ln0,delta,dep=stage_camera/a\  compose(s,camera,n,f,k,idx);delta=tuple(camera.location-ca0.translation)' render_v2.py
render() {
  local script="$1" job="$2"
  shift 2
  echo "Render native Blender job $job"
  blender -t 3 --disable-autoexec -b --python-exit-code 97 -P "$script" -- "$job" full "$@" >>build.log 2>&1
}
cp camera/{reaction.py,replace_reaction.py,costume.py} .
export JAX_STAGE="$PWD" JAX_ENCODE="$PWD/scene-out"
sed -i '/^from lens import compose/a from costume import setup as dress_scene' render_v2.py
sed -i '/^  poses=acting/i\  dress_scene(s)' render_v2.py
sed -i 's/render.threads=2/render.threads=4/' render_v2.py
case "$1" in
 2) render render_v2.py 2 ;;
 3) render render_v2.py 3; render render_v2.py 4; render reaction.py 4 574 576; python3 replace_reaction.py ;;
 4) render render_v2.py 5; render exterior.py 6; render render_v2.py 7 ;;
 6) render render_v2.py 9 ;;
 7) render render_v2.py 10; render render_v2.py 11 ;;
 9) render render_v2.py 13; render render_v2.py 14 ;;
 10) render exterior.py 15; render render_v2.py 16; render render_v2.py 17 ;;
 11) render render_v2.py 18; render render_v2.py 19; render render_v2.py 20; render exterior.py 21 ;;
 1) render render_v2.py 0 ;;
 12) render render_v2.py 1 110; render exterior.py 1 $(seq 110 2 152) ;;
 13) render exterior.py 1 $(seq 154 2 196) ;;
 14) render exterior.py 1 $(seq 198 2 238) ;;
 5) render render_v2.py 8 ;;
 8) render render_v2.py 12 ;;
 *) exit 2 ;;
esac
JAX_STAGE="$PWD" JAX_ENCODE="$PWD/scene-out" python3 encode.py "$1"
cat receipts/*_full.jsonl > "scene-out/scene-$1.jsonl"
cp costume.jsonl "scene-out/look-$1.jsonl"
