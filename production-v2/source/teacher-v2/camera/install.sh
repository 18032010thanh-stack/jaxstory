#!/usr/bin/env bash
set -euo pipefail
test "${GITHUB_ACTIONS:-}" = true
sudo apt-get update -qq
sudo apt-get install -y -qq --no-install-recommends ffmpeg python3-pil python3-numpy python3-scipy python3-opencv fonts-dejavu-core zstd unzip libegl1 libegl-mesa0 libgl1-mesa-dri libxrender1 libxi6 libxfixes3 libxkbcommon0 libsm6 libxxf86vm1 libxinerama1 libxcursor1 libxrandr2 libxkbcommon-x11-0 xvfb xauth libgl1 libxext6 libdbus-1-3 > /tmp/apt-install.log
mkdir -p /tmp/jax-tools
ln -s /usr/bin/python3 /tmp/jax-tools/python
ln -s /usr/bin/python3 /tmp/jax-tools/python3
echo /tmp/jax-tools >> "$GITHUB_PATH"
if [[ "$1" == blender ]]; then
  cd /tmp
  url=https://download.blender.org/release/Blender4.3
  file=blender-4.3.2-linux-x64.tar.xz
  # Blender's public release mirrors distribute the identical, checksummed archive.
  fetch_blender(){
    local target="$1" base
    for base in "$url" https://ftp.halifax.rwth-aachen.de/blender/release/Blender4.3 https://mirrors.dotsrc.org/blender/release/Blender4.3; do
      if curl --connect-timeout 20 --max-time 150 -fLsS "$base/$target" -o "$target.part"; then
        mv "$target.part" "$target"
        return
      fi
    done
    return 1
  }
  fetch_blender blender-4.3.2.sha256
  fetch_blender "$file"
  grep "$file$" blender-4.3.2.sha256 | sha256sum -c -
  tar xf "$file"
  echo /tmp/blender-4.3.2-linux-x64 >> "$GITHUB_PATH"
fi
