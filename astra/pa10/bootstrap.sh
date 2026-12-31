set -euo pipefail
test "$GITHUB_ACTIONS" = true
test "$(git -C pinned rev-parse HEAD)" = 528cd2dfec61b8ef20bd9cd8731ceacacb4be310
base="$(pwd)"
work="$RUNNER_TEMP/astra"
mkdir -p "$work"/{panel,job}
cd "$work"
sudo apt-get -o Acquire::Retries=3 update -qq > apt.log
sudo apt-get -o Acquire::Retries=3 install -y -qq --no-install-recommends ffmpeg python3-numpy python3-pil zstd unzip fonts-dejavu-core libegl1 libgl1 libxi6 libxfixes3 libxkbcommon0 libxrender1 libsm6 libxxf86vm1 libxinerama1 libxcursor1 libxrandr2 libxkbcommon-x11-0 libxext6 libdbus-1-3 >> apt.log
file=blender-4.3.2-linux-x64.tar.xz
for url in https://download.blender.org/release/Blender4.3 https://ftp.halifax.rwth-aachen.de/blender/release/Blender4.3 https://mirrors.dotsrc.org/blender/release/Blender4.3; do
  if curl -fsSL --connect-timeout 20 --max-time 180 "$url/blender-4.3.2.sha256" -o sums &&
     curl -fsSL --connect-timeout 20 --max-time 240 "$url/$file" -o "$file" &&
     grep "$file$" sums | sha256sum -c -; then break; fi
done
grep "$file$" sums | sha256sum -c -
tar xf "$file"
echo "$work/blender-4.3.2-linux-x64" >> "$GITHUB_PATH"
pin=80a4d152e7f34c38513b5b0d8279552b41dc468f
curl -fLsS --retry 3 "https://raw.githubusercontent.com/$GITHUB_REPOSITORY/$pin/handoff/face/RbxFacePanelRig_v0.1_MrXen0.zip" -o panel.zip
test "$(git hash-object panel.zip)" = 56b3a1e85ab8344bce2a63cc3ffa8ddb258703bc
unzip -qo panel.zip -d panel
src="$base/pinned/production-assets/source"
python3 "$src/teacher/scripts/restore_transport.py" --group cast --output "$work" > restore.log
/usr/bin/python3 "$base/astra/pa10/fabric.py"
for scene in scene02 scene03 scene08 scene10; do
  python3 "$src/teacher-$scene/scripts/restore_transport.py" --group "$scene" --output "$work" >> restore.log
done
/usr/bin/python3 "$base/astra/pa10/paper.py"
