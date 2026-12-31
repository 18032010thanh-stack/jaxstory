#!/usr/bin/env bash
set -euo pipefail
url='https://files.pythonhosted.org/packages/e6/99/fdf65cc539e266ab93546c261bdf98411fe165c6e4e13f9dbf597097192b/pillow-13.0.0-cp312-cp312-manylinux_2_27_x86_64.manylinux_2_28_x86_64.whl'
hash='42d63be3af4f9b951b199b0a9d23365d37ab14687e6d77b74940432c8515c4ca'
python=/usr/bin/python3
"$python" -c 'import sys;assert sys.version_info[:2]==(3,12),sys.version'
p="$RUNNER_TEMP/pillow-release.whl";lib="$RUNNER_TEMP/reproducible-image-library";mkdir -p "$lib"
curl -fLsS --retry 3 "$url" -o "$p";echo "$hash  $p"|sha256sum -c -
"$python" -m zipfile -e "$p" "$lib"
export PYTHONPATH="$lib"
"$python" -c 'import PIL;assert PIL.__version__=="13.0.0",PIL.__version__'
"$python" "$EP_ROOT/ci/materialize.py"
"$python" - <<'PY'
import os,json,hashlib
from pathlib import Path
q=Path(os.environ['EP_ROOT']);want=json.load(open(q/'ci/approved-atlas-sha256.json'));assert len(want)==11
for n,x in want.items():
 r=hashlib.sha256((q/'native/atlas'/n).read_bytes()).hexdigest();assert r==x,(n,r,x)
print('ALL ELEVEN APPROVED FACE ATLAS FILES BIT IDENTICAL; no new/rerendered texture substituted.')
PY
