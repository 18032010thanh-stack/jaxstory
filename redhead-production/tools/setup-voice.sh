#!/usr/bin/env bash
set -euo pipefail
test "${GITHUB_ACTIONS:-}" = true
root="${RUNNER_TEMP:?}/redhead-voice"
mkdir -p "$root/wheels"
python3 -m venv "$root/venv"
"$root/venv/bin/pip" -q download --only-binary=:all: --no-deps piper-tts==1.9.3 -d "$root/wheels"
wheel=$(find "$root/wheels" -name '*.whl' -type f)
printf 'f84d62c0135feead44764c4c01c4c16c6808dff6494318f77002213ed72d6002  %s\n' "$wheel" | sha256sum -c -
"$root/venv/bin/pip" -q install "$wheel" numpy==2.2.6
base=https://huggingface.co/rhasspy/piper-voices/resolve/8d2c956a41f53fda9e69322732b123196795ab29/de/de_DE/thorsten/high
model="$root/de_DE-thorsten-high.onnx"
for name in de_DE-thorsten-high.onnx de_DE-thorsten-high.onnx.json MODEL_CARD; do
    curl -fLsS --retry 2 --max-time 120 "$base/$name" -o "$root/$name"
done
printf '9df1c43c61149ef9b39e618e2b861fbe41e1fcea9390b2dac62e8761573ea4f1  %s\n' "$model" | sha256sum -c -
printf '6de734444e4c3f9e33b7ebe2746dbc19b71e85f613e79c65acf623200b99a76a  %s\n' "$model.json" | sha256sum -c -
