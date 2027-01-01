#!/usr/bin/env bash
set -euo pipefail
archive=/tmp/blender-4.3.2-linux-x64.tar.xz
filename=blender-4.3.2-linux-x64.tar.xz
hash=4da1c956673c0485e63054e563ee69198cc8f80d8157dd7592dffc8a6a5592e6
for base in https://download.blender.org/release/Blender4.3 https://mirror.blender.org/release/Blender4.3; do
  if curl --fail --location --silent --show-error --retry 2 --connect-timeout 15 "$base/$filename" -o "$archive" && echo "$hash  $archive" | sha256sum -c; then
    tar xf "$archive" -C /tmp
    echo /tmp/blender-4.3.2-linux-x64 >> "$GITHUB_PATH"
    exit 0
  fi
  rm -f "$archive"
done
printf 'Verified official Blender 4.3.2 download unavailable\n' >&2
exit 1
