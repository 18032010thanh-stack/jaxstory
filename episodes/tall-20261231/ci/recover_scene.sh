#!/usr/bin/env bash
# Only completed picture art made by this episode on its own previous commit.
set -euo pipefail
base=52865348020; expected=527b1e97fa40e8019aff8f4f408adef7bf650f35
mkdir -p "$RUNNER_TEMP/deliver"
if [ "$EP_GROUP" != BCG ]; then echo NEED_RENDER=yes >> "$GITHUB_ENV"; exit 0; fi
h=$(gh api "repos/$GITHUB_REPOSITORY/actions/runs/$base" --jq '.head_sha');test "$h" = "$expected"
for z in $(seq 1 120); do
 state=$(gh api "repos/$GITHUB_REPOSITORY/actions/runs/$base" --jq '.status');[ "$state" = completed ] && break;sleep 14
done
need=
for seg in B C G;do
 if [ "$seg" = B ] || { [ "$EP_VER" = 2 ] && [ "$seg" = C ]; };then need=$need$seg;continue;fi
 case "$seg" in B) x=AB;;C) x=CDE;;G) x=GH;;esac
 name="Tall-$x-V$EP_VER-scene-motion-review";dest="$RUNNER_TEMP/original-$seg";mkdir -p "$dest"
 if gh run download "$base" -R "$GITHUB_REPOSITORY" --name "$name" --dir "$dest" && (cd "$dest";sha256sum -c pictures.sha256) && [ -f "$dest/TALL_${seg}_V${EP_VER}_15fps.mp4" ];then
  cp "$dest/TALL_${seg}_V${EP_VER}_15fps.mp4" "$dest/${seg}-clock.json" "$dest/${seg}-frames.json" "$RUNNER_TEMP/deliver/"
  printf '%s %s %s %s\n' "$seg" "$base" "$expected" "$name" >> "$RUNNER_TEMP/deliver/reused-private-picture-source.txt"
 else
  need=$need$seg
 fi
done
echo "EP_GROUP=$need" >> "$GITHUB_ENV"
if [ -n "$need" ];then echo NEED_RENDER=yes >> "$GITHUB_ENV";else echo NEED_RENDER=no >> "$GITHUB_ENV";fi
