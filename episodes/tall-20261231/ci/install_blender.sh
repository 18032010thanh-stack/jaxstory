#!/usr/bin/env bash
set -euo pipefail
want=4da1c956673c0485e63054e563ee69198cc8f80d8157dd7592dffc8a6a5592e6
file=Blender4.3/blender-4.3.2-linux-x64.tar.xz
for base in https://download.blender.org/release https://mirrors.ocf.berkeley.edu/blender/release https://mirror.clarkson.edu/blender/release https://mirrors.dotsrc.org/blender/release; do
  if curl -fLsS --retry 2 --retry-delay 2 "$base/$file" -o /tmp/bl.tar.xz && echo "$want  /tmp/bl.tar.xz"|sha256sum -c -; then ok=yes; break; fi
done
test "${ok:-no}" = yes
tar xf /tmp/bl.tar.xz -C /tmp
echo /tmp/blender-4.3.2-linux-x64 >> "$GITHUB_PATH"
sudo apt-get update -qq
sudo apt-get install -y --no-install-recommends libegl1 libegl-mesa0 libgl1-mesa-dri libxkbcommon0 python3-pil ffmpeg zstd xvfb xauth
