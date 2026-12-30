#!/usr/bin/env bash
set -euo pipefail
cd "$RUNNER_TEMP"
f=blender-4.3.2-linux-x64.tar.xz
sum=4da1c956673c0485e63054e563ee69198cc8f80d8157dd7592dffc8a6a5592e6
# The Foundation publishes these official release mirrors; only an archive
# with the pinned official SHA can be extracted/executed. Do not use apt's
# different renderer or switch denoising when a mirror rejects the connection.
set_ok=0
for base in https://mirror.blender.org/release/Blender4.3 https://download.blender.org/release/Blender4.3 https://ftp.nluug.nl/pub/graphics/blender/release/Blender4.3 https://mirrors.ocf.berkeley.edu/blender/release/Blender4.3 https://ftp.halifax.rwth-aachen.de/blender/release/Blender4.3; do
  if curl --proto '=https' --proto-redir '=https' --location --fail --silent --show-error --connect-timeout 20 --max-time 220 --retry 1 -o "$f" "$base/$f" && echo "$sum  $f" | sha256sum -c -; then set_ok=1;break;fi
done
test "$set_ok" = 1
tar -xJf "$f";echo "$RUNNER_TEMP/blender-4.3.2-linux-x64" >> "$GITHUB_PATH"
if ! command -v ffmpeg >/dev/null; then sudo apt-get -qq update && sudo apt-get -qq install -y ffmpeg; fi
