#!/usr/bin/env bash
set -euo pipefail
test "${GITHUB_ACTIONS:-}" = true
runtime="${RUNNER_TEMP:?}/redhead-blender"
mkdir -p "$runtime"
sudo apt-get update -qq
sudo apt-get install -y -qq --no-install-recommends ffmpeg xvfb xauth libgl1 libegl1 \
    libgl1-mesa-dri libxrender1 libxfixes3 libxi6 libxkbcommon0 libxxf86vm1 \
    libxinerama1 libxcursor1 libsm6 libdbus-1-3 fonts-dejavu-core > "$runtime/apt.log"
cd "$runtime"
archive=blender-5.1.2-linux-x64.tar.xz
digest=aaccb355f50183979b698bcce7467103a76261b5fa59f4972295842662a285fb
downloaded=no
for origin in https://download.blender.org/release/Blender5.1 \
    https://ftp.halifax.rwth-aachen.de/blender/release/Blender5.1 \
    https://mirrors.dotsrc.org/blender/release/Blender5.1; do
    if curl -fLsS --connect-timeout 12 --max-time 180 "$origin/$archive" -o "$archive.next" \
        && printf '%s  %s\n' "$digest" "$archive.next" | sha256sum -c -; then
        mv "$archive.next" "$archive"
        downloaded=yes
        break
    fi
done
test "$downloaded" = yes
tar xf "$archive"
"$runtime/blender-5.1.2-linux-x64/blender" --version | head -1
printf '%s\n' "$runtime/blender-5.1.2-linux-x64" >> "$GITHUB_PATH"
