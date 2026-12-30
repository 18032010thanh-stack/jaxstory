#!/usr/bin/env bash
set -euo pipefail
here=$(pwd)
root="$here/repo/production-assets/source"
out="$here/replay"
mkdir -p "$out/teacher" "$here/restore"
for d in teacher teacher-r4 teacher-scene02 teacher-scene03 teacher-scene03-r9 teacher-scene04 teacher-scene05 teacher-scene06 teacher-scene07 teacher-scene08 teacher-scene09 teacher-scene10 teacher-scene11 teacher-audio-original; do
  while ! [ -d "$root/$d" ]; do sleep 1; done
  [[ "$d" == teacher-audio-original ]] || cp -a "$root/$d/replay/teacher/." "$out/teacher/"
  dest="$here/restore/$d"; mkdir -p "$dest"
  mapfile -t groups < <(python -c 'import json,sys; print(*json.load(open(sys.argv[1]))["groups"],sep="\n")' "$root/$d/TRANSPORT.json")
  for g in "${groups[@]}"; do (cd "$root/$d"; python scripts/restore_transport.py --group "$g" --output "$dest"); done
done
mkdir -p "$out/teacher/face" "$out/teacher/cast_c1"
(cd "$out/teacher/face"; unzip -qo "$here/repo/handoff/face/RbxFacePanelRig_v0.1_MrXen0.zip"; unzip -qo "$here/repo/handoff/face/exporter-773bc81.zip")
ln -snf "$here/repo" "$out/repo"
