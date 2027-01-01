#!/usr/bin/env bash
set -euo pipefail
work=$1
mkdir -p "$work" "$work/fabric" "$work/panel"
raw=https://raw.githubusercontent.com/18032010thanh-stack/jaxstory
old=528cd2dfec61b8ef20bd9cd8731ceacacb4be310
canonical=80a4d152e7f34c38513b5b0d8279552b41dc468f
family=b4cb036572b96b840bb7bb04b553ddd0688717d7
fetch(){ curl --fail --location --silent --show-error --retry 3 "$1" -o "$2"; }
fetch "$raw/$old/production-assets/source/teacher/parts/cast/cast.tar.zst.part01" "$work/part01"
fetch "$raw/$old/production-assets/source/teacher/parts/cast/cast.tar.zst.part02" "$work/part02"
echo 'bf7051d0f1aacde0a60136169a159fde596fe409e924beea4a7d7377c7e19005  part01' > "$work/parts.sha256"
echo 'c151a3d85eb75b229096e1b1d219fe12947d4872319a1679f6acf50e12e02467  part02' >> "$work/parts.sha256"
(cd "$work"; sha256sum -c parts.sha256; cat part01 part02 | zstd -d | tar -xf -; mv cast/Teacher_C6_EDITABLE.blend .; echo 'bddd6cf7a2a739fd7d14a2920cca8d73e284af033abcaa3d68deda1f8a25531d  Teacher_C6_EDITABLE.blend'|sha256sum -c; rm -f part01 part02)
fetch "$raw/$canonical/handoff/face/RbxFacePanelRig_v0.1_MrXen0.zip" "$work/panel.zip"
(cd "$work"; echo '4d5f34b6c796979abba2c9a845d3f81625b630a953684bffee3249cf2a84a89f  panel.zip'|sha256sum -c; unzip -q panel.zip -d panel)
fetch "$raw/$family/astra/pa10/fabric.py" "$work/fabric.py"
(cd "$work/fabric"; python3 ../fabric.py)
fetch "$raw/$family/lab/Dad-Tank-V2.blend" "$work/Dad-Tank-V2.blend"
(cd "$work"; echo '185881115e4cac44fa2794e9909e5bda55c524f5e305a97e29e34d4876a322b4  Dad-Tank-V2.blend'|sha256sum -c)
fetch "$raw/$family/production-assets/source/teacher/scripts/relink_project_misc.py" "$work/relink_project_misc.py"
(cd "$work"; echo '8608a51e7b2a04505cf138ea9d3c640853940130de1e4d5aaae8fc221e366b28  relink_project_misc.py'|sha256sum -c)
