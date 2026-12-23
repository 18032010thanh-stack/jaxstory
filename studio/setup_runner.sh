#!/usr/bin/env bash
# Reuse only non-privileged runtime files, never install cached packages as root.
set -euo pipefail
root=$PWD/.runtime
if [[ ! -x .venv/bin/python || ! -f $root/ready ]]; then
  python3 -m venv .venv
  .venv/bin/pip install --disable-pip-version-check -q -r studio/renderer.txt &
  pip_pid=$!
  apt_opts=(-o Dir::Etc::sourcelist=sources.list.d/ubuntu.sources -o Dir::Etc::sourceparts=- -o Acquire::Retries=2 -o Acquire::http::Timeout=15)
  if [[ ! -f /etc/apt/sources.list.d/ubuntu.sources ]]; then apt_opts=(); fi
  sudo apt-get "${apt_opts[@]}" update -qq
  mkdir -p /tmp/jax-debs/partial "$root"
  sudo apt-get "${apt_opts[@]}" -o Dir::Cache::archives=/tmp/jax-debs --download-only install -y --no-install-recommends ffmpeg libegl1 libegl-mesa0 libgl1-mesa-dri
  for package in /tmp/jax-debs/*.deb; do
    [[ ! -e $package ]] || dpkg-deb -x "$package" "$root"
  done
  wait "$pip_pid"
  touch "$root/ready"
fi
export PATH="$root/usr/bin:$PATH"
export LD_LIBRARY_PATH="$root/usr/lib/x86_64-linux-gnu:$root/usr/lib/x86_64-linux-gnu/blas:$root/usr/lib/x86_64-linux-gnu/lapack:$root/usr/lib/x86_64-linux-gnu/pulseaudio:${LD_LIBRARY_PATH:-}"
export __EGL_VENDOR_LIBRARY_DIRS="$root/usr/share/glvnd/egl_vendor.d:/usr/share/glvnd/egl_vendor.d"
echo "$root/usr/bin" >> "$GITHUB_PATH"
echo "LD_LIBRARY_PATH=$LD_LIBRARY_PATH" >> "$GITHUB_ENV"
echo "__EGL_VENDOR_LIBRARY_DIRS=$__EGL_VENDOR_LIBRARY_DIRS" >> "$GITHUB_ENV"
probe_stack() {
  ffprobe -version >/dev/null && ffmpeg -version >/dev/null &&
    .venv/bin/python -c 'import moderngl as gl; print(gl.create_standalone_context(backend="egl").info["GL_RENDERER"])'
}
if ! probe_stack; then
  echo '::warning::Incomplete cached system libraries. Using Ubuntu packages.'
  sudo apt-get update -qq
  sudo apt-get install -y --no-install-recommends ffmpeg libegl1 libegl-mesa0 libgl1-mesa-dri
  probe_stack
fi
