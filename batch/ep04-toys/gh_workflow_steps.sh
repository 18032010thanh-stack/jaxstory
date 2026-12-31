#!/usr/bin/env bash
# Intended only as composed step of authorized owner workflow, not a dispatch file.
# Sequential phases can be separate executable GitHub jobs with verified lineage.
# Never upload packed cast/native or the owner's source/audio.
set -euo pipefail
: "${GITHUB_ACTIONS:?Actions only}" "${GITHUB_RUN_ID:?Actual provider ID required}" "${RUNNER_TEMP:?Actual runner temp required}"
test "$GITHUB_ACTIONS" = true
test "${GITHUB_REPOSITORY:?}" = 18032010thanh-stack/jaxstory
repo="$(git rev-parse --show-toplevel)"
here="$repo/batch/ep04-toys"
v="$repo/production-v1-system/v1.py"
py=/usr/bin/python3
case "${1:?phase}" in
  assemble)
    : "${JOB:?Private job folder}"
    mkdir -m 700 -p "$JOB/deps"
    NATIVE_DIR="$JOB/deps/build"
    "$py" "$here/runner_prepare.py" "$NATIVE_DIR" --blender blender --stage "${STAGE:-v11}"
    install -D -m 600 "$here/source-clock.json" "$JOB/source-clock.json"
    install -D -m 600 "$here/dialogue-vi.srt" "$JOB/dialogue-vi.srt"
    install -D -m 600 "$repo/batch/language-policy-approval.json" "$JOB/language-policy-approval.json"
    cp "$here/source-beats.json" "$JOB/source-beats.json"; cp "$here/prop_sources.json" "$JOB/prop_sources.json"
    cp "$here/stage-spec-template.json" "$JOB/spec.json"
    install -D -m 600 "$here/source-motion-map.md" "$JOB/source-motion-map.md"
    install -D -m 600 "$here/face-expression-plan.json" "$JOB/face-expression-plan.json"
    blender -b "$NATIVE_DIR/native.blend" --disable-autoexec -t 2 --python-exit-code 92 --python "$here/slice_opening.py" -- "$JOB/opening-slice.blend"
    blender -b "$JOB/opening-slice.blend" --disable-autoexec -t 2 --python-exit-code 92 --python "$here/lock_private_blend_deps.py" -- "$JOB" "$JOB/native.blend" "$JOB/rebased-deps.json"
    blender -b "$JOB/native.blend" --disable-autoexec -t 2 --python-exit-code 92 --python "$here/author_inventory.py" -- "$JOB/inventory.json"
    blender -b "$JOB/native.blend" --disable-autoexec -t 2 --python-exit-code 92 --python "$here/entry_cinematic.py" -- "$JOB"
    blender -b "$JOB/native.blend" --disable-autoexec -t 2 --python-exit-code 92 --python "$here/visibility_preflight.py" -- "$JOB/visibility-preflight.json" opening
    "$py" -c 'import json,sys; assert not json.load(open(sys.argv[1]))["absent_required_role_shots"]' "$JOB/visibility-preflight.json"
    blender -b "$JOB/native.blend" --disable-autoexec -t 2 --python-exit-code 92 --python "$here/opening_visual_logic.py" -- "$JOB/opening-visual-logic.json"
    blender -b "$JOB/native.blend" --disable-autoexec -t 2 --python-exit-code 92 --python "$here/r24_focal_proof.py" -- "$JOB/opening-r24-focal-proof.json"
    blender -b "$JOB/native.blend" --disable-autoexec -t 2 --python-exit-code 92 --python "$here/r24_physical_focal.py" -- "$JOB/opening-r24-physical-focal.json"
    blender -b "$NATIVE_DIR/neutral-cast-private.blend" --disable-autoexec -t 2 --python-exit-code 92 --python "$here/lock_private_blend_deps.py" -- "$JOB" "$JOB/donor.native.blend" "$JOB/rebased-donor-deps.json"
    blender -b "$JOB/donor.native.blend" --disable-autoexec -t 2 --python-exit-code 92 --python "$here/author_inventory.py" -- "$JOB/donor-inventory.json"
    MISC_INPUT="$JOB/deps/build/private-redhead/Misc"
    test -d "$MISC_INPUT"
    blender -b "$JOB/native.blend" --disable-autoexec -t 2 --python-exit-code 92 --python "$here/face_source_preflight.py" -- opening "$JOB/face-expression-plan.json" "$MISC_INPUT" "$JOB/live-face-witness.json"
    blender -b "$JOB/donor.native.blend" --disable-autoexec -t 2 --python-exit-code 92 --python "$here/face_source_preflight.py" -- neutral "$JOB/face-expression-plan.json" "$MISC_INPUT" "$JOB/neutral-face-witness.json"
    "$py" "$here/spec_entries.py" "$JOB" bind
    ;;
  collect)
    : "${JOB:?Job scope and complete spec required}"
    blender -b "$JOB/native.blend" --disable-autoexec -t 2 --python-exit-code 92 --python "$here/opening_motion_numeric.py" -- "$JOB"
    blender -b "$JOB/native.blend" --disable-autoexec -t 2 --python-exit-code 92 --python "$here/opening_whole_motion_numeric.py" -- "$JOB/opening-whole-motion-numeric.json"
    blender -b "$JOB/native.blend" --disable-autoexec -t 2 --python-exit-code 92 --python "$here/opening_prone_contact_proof.py" -- "$JOB/opening-prone-route-active-proof.json"
    blender -b "$JOB/native.blend" --disable-autoexec -t 2 --python-exit-code 92 --python "$here/opening_threshold_gait_proof.py" -- "$JOB/opening-threshold-actual-gait.json"
    bash "$here/collect_style_reader.sh" "$JOB" "$JOB/native-evidence.json"
    blender -b "$JOB/native.blend" --disable-autoexec -t 2 --python-exit-code 92 --python "$here/provider_candidate_visibility.py" -- "$JOB"
    "$py" "$here/spec_entries.py" "$JOB" donor
    restore_spec() { mv "$JOB/scene-spec.actual.json" "$JOB/spec.json"; }
    trap restore_spec EXIT
    bash "$here/collect_style_reader.sh" "$JOB" "$JOB/donor.json"
    ;;
  contract)
    : "${JOB:?Job scope and full actual evidence required}"
    "$py" "$here/entry_contract.py" "$JOB"
    ;;
  init)
    : "${JOB:?Physical-review signed by independent QA and root, contract, donor proof, story and cinematic plan required}"
    "$py" "$v" init "$JOB"
    ;;
  partition)
    : "${JOB:?Canonical initialized job}" "${CAPACITY:?Owner and root verified actual provider capacity JSON}" "${PLAN:?Output runner plan}"
    : "${START_ORDINAL:?}" "${END_ORDINAL:?}"
    "$py" "$v" runner-partition "$JOB" "$CAPACITY" "$PLAN" --workers 1 --only "$START_ORDINAL:$END_ORDINAL"
    ;;
  render)
    : "${SHARD_JOB:?}" "${PLAN:?}" "${SHARD:?}" "${RUNNER_PROOF:?Actual matching policy proof, no synthetic values}"
    "$py" "$v" render "$SHARD_JOB" --threads 2 --runner-plan "$PLAN" --shard "$SHARD" --runner-proof "$RUNNER_PROOF"
    ;;
  *) exit 64 ;;
esac
