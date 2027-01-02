#!/usr/bin/env bash
set -euo pipefail
clip=${1:?Supply one exact file from tools/motion.py}
target=${2:?Supply a new isolated checkout directory}
[[ "$clip" =~ ^[0-9]{3}-[A-Za-z0-9_-]+\.blend$ ]]
test ! -e "$target"
GIT_LFS_SKIP_SMUDGE=1 git clone --quiet --depth=1 --filter=blob:none --no-checkout --single-branch \
  --branch viet/jax-r6-motion https://github.com/18032010thanh-stack/jaxstory.git "$target"
git -C "$target" sparse-checkout init --no-cone
git -C "$target" sparse-checkout set /assets/r6-blender/README.md "/assets/r6-blender/$clip"
GIT_LFS_SKIP_SMUDGE=1 git -C "$target" checkout --quiet viet/jax-r6-motion
actual_branch=$(git -C "$target" branch --show-current)
printf '%s\n' "$actual_branch"
test "$actual_branch" = viet/jax-r6-motion
test "$(git -C "$target" rev-parse HEAD)" = 06547376c2af2385ecaaba183df4e6f8fae10133
test -s "$target/assets/r6-blender/$clip"
sha256sum "$target/assets/r6-blender/$clip"
