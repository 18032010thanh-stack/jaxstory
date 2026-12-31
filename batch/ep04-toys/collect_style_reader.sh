#!/usr/bin/env bash
# Same-schema pinned actual reader. Owner's single exact GitHub lane only.
set -euo pipefail
job="${1:?private job}"
out="${2:?snapshot}"
w="${EP04_STYLE_READER:-stock}"
test "$GITHUB_ACTIONS" = true
test "$RUNNER_ENVIRONMENT" = github-hosted
test "$GITHUB_REPOSITORY" = 18032010thanh-stack/jaxstory
test -n "$GITHUB_RUN_ID"
case "$w" in stock|verified-cache) ;; *) exit 64;; esac
repo="$(git rev-parse --show-toplevel)"
stock="$repo/production-v1-system/style_collect.py"
expected_stock=93d240097da05f27f310f1b948bb25a47719b2d36bb1a8697d0186449a3f0dd1
expected_cache=d266afa893705931f38fb8b206e8b9c06ab86f7ce54d9b1f82f24c0337d5ce4a
expected_commit=345cf4cb06b304b25ebe117296f3be50f03945b3
# Stock is the exact reviewed reader from the original scope, never a silent third version.
printf '%s  %s\n' "$expected_stock" "$stock" | sha256sum --check --status
case "$out" in "$job/native-evidence.json"|"$job/donor.json") ;; *) exit 64;; esac
test ! -e "$out"; test ! -e "$out.partial"
c="$RUNNER_TEMP/ep04-exact-style-collector.py"
spec_native=$(/usr/bin/python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["native_blend"])' "$job/spec.json")
case "$spec_native" in native.blend|donor.native.blend) ;; *) exit 64;; esac
valid_json() {
  /usr/bin/python3 - "$job" "$out.partial" <<'PY'
import hashlib,json,sys
from pathlib import Path
J=Path(sys.argv[1]); p=Path(sys.argv[2]); s=json.loads((J/"spec.json").read_text()); o=json.loads(p.read_text())
assert o["method"]=="actual-loaded-blender-style-v1" and o["frame_range"]==s["output_ordinals"]
assert o["native_sha256"]==hashlib.sha256((J/s["native_blend"]).read_bytes()).hexdigest()
keys={str(i) for i in range(s["output_ordinals"][0],s["output_ordinals"][1]+1)}
assert set(o['frames'])==set(o['diagnostics'])==set(o['cinematic'])==keys
PY
}
selected=stock
if [ "$w" = verified-cache ];then
  if ! test -s "$c"; then
    url="https://raw.githubusercontent.com/18032010thanh-stack/jaxstory/$expected_commit/production-v1-system/style_collect.py"
    if curl -fsS --retry 1 --max-time 24 --location "$url" -o "$c.part" && \
      printf '%s  %s\n' "$expected_cache" "$c.part" | sha256sum --check --status; then
      mv "$c.part" "$c"
    else
      rm -f "$c.part"
    fi
  fi
  if test -s "$c" && printf '%s  %s\n' "$expected_cache" "$c" | sha256sum --check --status; then
    # A1's verified mechanism is on this isolated scratch checkout only;
    # the exact v1 wrapper still takes its lock, verifies profile/clock/hash,
    # and runs the arch-consistent actual reader under Blender for both modes.
    verified_stock_copy="$RUNNER_TEMP/ep04-style-stock-original.py"
    cp "$stock" "$verified_stock_copy"
    printf '%s  %s\n' "$expected_stock" "$verified_stock_copy" | sha256sum --check --status
    restore_stock() {
      cp "$verified_stock_copy" "$stock.stock-restore"
      mv "$stock.stock-restore" "$stock"
      printf '%s  %s\n' "$expected_stock" "$stock" | sha256sum --check --status
    }
    trap restore_stock EXIT
    cp "$c" "$stock.cache-next"
    mv "$stock.cache-next" "$stock"
    if /usr/bin/python3 "$repo/production-v1-system/v1.py" style-collect "$job" "$out.partial" --threads 2 && valid_json; then
      selected=verified-cache
    else
      rm -f "$out.partial"
      printf '%s\n' 'Verified reader did not produce the exact expected full snapshot. Using original stock guard.'
    fi
    restore_stock
    trap - EXIT
  fi
fi
if [ "$selected" = stock ];then
  /usr/bin/python3 "$repo/production-v1-system/v1.py" style-collect "$job" "$out.partial" --threads 2
  valid_json
fi
mv "$out.partial" "$out"
printf '%s\n' "Actual GitHub native style reader: $selected, $spec_native, requested $w"
/usr/bin/python3 - "$job" "$out" "$selected" "$expected_stock" "$expected_cache" "$w" "$expected_commit" <<'PY'
import hashlib,json,sys
from pathlib import Path
job,artifact,chosen,stock,opt,w,commit=sys.argv[1:];a=Path(artifact)
record={"requested":w,"actual":chosen,
        "script_sha256":stock if chosen=="stock" else opt,
        "verified_cache_commit":commit if chosen=="verified-cache" else None,
        "actual_full_snapshot_sha256":hashlib.sha256(a.read_bytes()).hexdigest(),
        "scope":"Reader selection only; not approval or render proof."}
p=Path(job)/(a.name+".reader.json");p.write_text(json.dumps(record,indent=2)+"\n")
PY
