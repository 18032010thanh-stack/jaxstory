#!/usr/bin/env bash
# Deliberately not installed under .github/workflows. Owner/root must wire a fresh review-only provider.
# Call once after pinned runner_prepare (and before slicing or locked dependency rebase).
set -euo pipefail
: "${GITHUB_ACTIONS:?official GitHub Actions only}" "${GITHUB_RUN_ID:?actual provider run required}" "${RUNNER_TEMP:?isolated transit required}"
test "$GITHUB_ACTIONS" = true
test "${GITHUB_REPOSITORY:-}" = "18032010thanh-stack/jaxstory"
test "$#" -eq 2
job="$(realpath "$1")"
proof="$(realpath -m "$2")"
case "$job/" in "$RUNNER_TEMP/"*) ;; *) echo 'private runner job path required' >&2; exit 61;; esac
case "$proof/" in "$RUNNER_TEMP/"*) ;; *) echo 'private runner evidence path required' >&2; exit 62;; esac
repo="$(git rev-parse --show-toplevel)"; ep="$repo/batch/ep04-toys"; recipe="$ep/recovery-20270101"
install -d -m 700 "$proof"
test -f "$job/native.blend"
test ! -e "$job/native-pre-recovery.blend"
mv "$job/native.blend" "$job/native-pre-recovery.blend"
blender -b "$job/native-pre-recovery.blend" --disable-autoexec -t 2 --python-exit-code 92 --python "$recipe/r27_reconstruct_motion.py" -- "$job/native-motion-recovery.blend" "$proof/reconstructed-motion-producer.json" "$ep/r24_focal_proof.py"
# A fresh provider must never turn a known local failure into eligibility.
# The source toy must remain partially visible through the actual last sample.
python3 - "$proof/reconstructed-motion-producer.json" <<'PY'
import json,sys
q=json.load(open(sys.argv[1]))
assert len(q['pledge'])==47 and len(q['intercept'])==34 and len(q['prone'])==49
assert all(all(v['real_features'].values()) and v['placard_width']>.42 and min(v['child_and_observer_fit'].values())>=0 for v in q['pledge'])
assert not q['child_camera'].get('hold_final_source_object_visibility') and len(q['child_camera'])==5
assert q['intercept'][28]['f']==120 and q['intercept'][28]['engine_bottom']<.06 and q['intercept'][29]['engine_bottom']>.10
PY
blender -b "$job/native-motion-recovery.blend" --disable-autoexec -t 2 --python-exit-code 92 --python "$recipe/r28_bright_cartoon_palette.py" -- "$job/native.blend" "$proof/bright-cartoon-style-producer.json"
test -f "$job/native.blend"
test "$(find "$proof" -maxdepth 1 -type f -name '*.json' | wc -l)" -ge 2
# Do not upload any .blend or private inputs. Only safe numeric files, supported authored receipts
# or real root-reviewed generated witness PNGs use an official checked GitHub artifact route.
