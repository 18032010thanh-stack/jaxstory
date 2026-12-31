#!/bin/bash
set -euo pipefail
test "${GITHUB_ACTIONS}" = true
test "${GITHUB_REPOSITORY}" = 18032010thanh-stack/jaxstory
sudo apt-get -o Acquire::Retries=3 update -qq
sudo apt-get -o Acquire::Retries=3 install -y -qq --no-install-recommends python3-numpy python3-pil ffmpeg xz-utils libegl1 libgl1 libxi6 libxfixes3 libxext6 libdbus-1-3 libsm6 libxrender1 libxcursor1 libxrandr2 libxinerama1
cd "$RUNNER_TEMP"
f=blender-4.3.2-linux-x64.tar.xz
curl --fail --location --retry 3 https://download.blender.org/release/Blender4.3/blender-4.3.2.sha256 -o blender.sha256
curl --fail --location --retry 3 "https://download.blender.org/release/Blender4.3/$f" -o "$f"
grep "$f$" blender.sha256 | sha256sum -c -
tar xf "$f"
echo "$RUNNER_TEMP/blender-4.3.2-linux-x64" >> "$GITHUB_PATH"
