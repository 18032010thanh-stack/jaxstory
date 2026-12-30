#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
P="$PWD"
GIT_URL=https://github.com/18032010thanh-stack/jaxstory.git
V1=528cd2dfec61b8ef20bd9cd8731ceacacb4be310
CANON=80a4d152e7f34c38513b5b0d8279552b41dc468f
for cmd in git blender ffmpeg ffprobe zstd unzip python3; do command -v "$cmd" >/dev/null; done
python3 -c 'import numpy,scipy,PIL'
clone_pin(){
 target=$1; pin=$2; shift 2
 if [ ! -d "$target/.git" ]; then
  mkdir -p "$target"; git -C "$target" init -q
  git -C "$target" remote add origin "$GIT_URL"
  git -C "$target" config remote.origin.promisor true
  git -C "$target" config remote.origin.partialclonefilter blob:none
  git -C "$target" fetch --depth=1 --filter=blob:none origin "$pin"
  git -C "$target" sparse-checkout init --cone
  git -C "$target" sparse-checkout set "$@"
  git -C "$target" checkout --detach FETCH_HEAD
 fi
 test "$(git -C "$target" rev-parse HEAD)" = "$pin"
}
T=production-assets/source
clone_pin "$P/repo" "$V1" "$T/teacher" "$T/teacher-r4" "$T/teacher-audio-original" "$T/teacher-scene02" "$T/teacher-scene03" "$T/teacher-scene03-r9" "$T/teacher-scene04" "$T/teacher-scene05" "$T/teacher-scene06" "$T/teacher-scene07" "$T/teacher-scene08" "$T/teacher-scene09" "$T/teacher-scene10" "$T/teacher-scene11" production-assets/final-candidates/teacher-v1-native1080-av/scripts handoff/face
clone_pin "$P/private/canonical-repo" "$CANON" assets/cast lab/v2 scripts handoff/face
bash hydrate.sh
mkdir -p "$P/private/canonical"
unzip -qo "$P/private/canonical-repo/handoff/face/RbxFacePanelRig_v0.1_MrXen0.zip" -d "$P/private/canonical"
MISC="$(find "$P/private/canonical" -type d -path '*/textures/Misc' -print -quit)"
test -n "$MISC"
ln -snf "$P/private/canonical-repo" "$P/replay/repo"
F="$P/replay/teacher/cast_c1/Teacher_Cast_C6_candidate.blend"
if [ ! -s "$F" ]; then
 blender -t 2 --disable-autoexec -b "$P/restore/teacher/cast/Teacher_C6_EDITABLE.blend" --python-exit-code 97 --python "$P/repo/production-assets/source/teacher/scripts/relink_project_misc.py" -- --misc-dir "$MISC" --output "$F"
fi
python3 prepare_inputs.py
python3 v2_timeline.py
