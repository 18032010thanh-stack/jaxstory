#!/usr/bin/env bash
set -Eeuo pipefail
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
cp camera/{family,vi_scene}.py .
mkdir -p cloth; (cd cloth && python3 ../camera/fabric.py)
export JAX_STAGE="$PWD" JAX_ENCODE="$PWD/scene-out"
sed -i '/^from lens import compose/a from family import setup as dress_scene,perform,undo' render_v2.py
sed -i '/^  poses=acting/i\  dress_scene(s)' render_v2.py
sed -i 's/render.threads=2/render.threads=4/' render_v2.py
sed -i 's/ex=EXTRA.get(f,(0,.*$/ex=0/;s/idx=MAP\[f\]+k/idx=f\/\/2/;s/compose(s,camera,n,f,k,idx)/compose(s,camera,n,f,k,MAP[f])/; /  hs,heads=state_sha/i\  restore=perform(s,n,f)
 /  camera.matrix_world=ca0/i\  undo(restore)' render_v2.py
if [[ "${TEACHER_CHECK_ONLY:-0}" == 1 ]]; then
  python3 camera/caption_map.py . --check
  python3 camera/preflight/instrument.py
  # Run exactly once per native source script. Job 1 covers the complete yard.
  for job in "$@"; do
    case "$job" in
      1|6|15|21) render exterior.py "$job" ;;
      *) render render_v2.py "$job" ;;
    esac
  done
  test -z "$(find frames -type f -print -quit)"
  exit 0
fi
run_part() {
case "$1" in
 2) render render_v2.py 2 ;;
 3) render render_v2.py 3; render render_v2.py 4 ;;
 4) render render_v2.py 5; render exterior.py 6; render render_v2.py 7 ;;
 6) render render_v2.py 9 ;;
 7) render render_v2.py 10; render render_v2.py 11 ;;
 9) render render_v2.py 13; render render_v2.py 14 ;;
 10) render exterior.py 15; render render_v2.py 16; render render_v2.py 17 ;;
 11) render render_v2.py 18; render render_v2.py 19; render render_v2.py 20; render exterior.py 21 ;;
 1) render render_v2.py 0 ;;
 12) render exterior.py 1 $(seq 110 2 152) ;;
 13) render exterior.py 1 $(seq 154 2 196) ;;
 14) render exterior.py 1 $(seq 198 2 238) ;;
 5) render render_v2.py 8 ;;
 8) render render_v2.py 12 ;;
 *) exit 2 ;;
esac
}
# A single setup serves both passes. Each Blender invocation has a fresh process.
if [[ "${TEACHER_INCREMENTAL:-0}" == 1 ]]; then
  python3 camera/caption_map.py . --check
  cp render_v2.py render_native.py
  TEACHER_CHECK_ONLY=1 python3 camera/preflight/instrument.py
  run_part "$1"
  test -z "$(find frames -type f -print -quit)"
  python3 camera/pipeline/part_gate.py "$1"
  mv render_native.py render_v2.py
  mv costume.jsonl dry-costume.jsonl
fi
run_part "$1"
JAX_STAGE="$PWD" JAX_ENCODE="$PWD/scene-out" python3 encode.py "$1"
cat receipts/*_full.jsonl > "scene-out/scene-$1.jsonl"
cp costume.jsonl "scene-out/look-$1.jsonl"
