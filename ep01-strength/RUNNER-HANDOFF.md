# EP01 staged execution handoff — still physically unapproved

## Safe preparation
1. Pin current isolated episode commit and the current central authority for the four-source Vietnamese exception. The episode includes unchanged Git objects from verified central commit dcfb4fa11baea903d06471bd58cd2376f04acdd7. Only batch/language-policy-approval.json plus the family/style guard updates carry this exception. Dad donor is the A5-native-approved Slipper-E stock object with official auburn Pal hair (A4 recipe pin fab215a8b29ad0964e01d9b3727cef7dae5b00ac); do not use earlier provisional burgundy donor helper.
2. In a separately allocated free standard GitHub Actions job running the official Blender 4.3.2 binary, with PATH pointing to that exact renderer and Python Pillow/NumPy, Zstd, and fonts installed, prepare a fresh private stage work directory. No Blender image render occurs during prep.

        export V="$GITHUB_WORKSPACE/production-v1-system/v1.py"
        export E="$GITHUB_WORKSPACE/ep01-strength"
        python3 "$E/prepare_strength.py" "$RUNNER_TEMP/strength-v11" --blender "$BLENDER" --scene s01-home
        J="$RUNNER_TEMP/strength-v11/native"
        "$BLENDER" -b --disable-autoexec "$J/Strength_V11_WORKING.blend" --threads 2 --python-exit-code 1 --python "$E/make_stage_inputs.py" -- "$J" s01-home
        cp "$GITHUB_WORKSPACE/batch/language-policy-approval.json" "$J/owner-language-approval.json"
        cp "$E/dialogue-vi.srt" "$J/dialogue-vi.srt"
        "$BLENDER" -b --disable-autoexec "$J/cast-neutral.blend" --threads 2 --python-exit-code 1 --python "$E/collect_donor.py" -- "$J"
        # In this fresh private work root, before any concurrent/read-locked init:
        ( mv "$J/spec.json" "$J/pre-neutral-actual-spec.json"
          trap 'mv -f "$J/pre-neutral-actual-spec.json" "$J/spec.json"' EXIT
          cp "$J/neutral-collection-spec.json" "$J/spec.json"
          python3 "$V" style-collect "$J" "$J/donor.json" --threads 2
        )
        python3 "$V" style-collect "$J" "$J/native.json" --threads 2
        python3 "$E/stage_metadata.py" "$J"

   Select the relevant coherent act ID from source-story.json for each independent attempt. Every existing referenced Blender image and append donor path is re-homed in native/deps, with byte preservation assertions; make_stage_inputs rejects any dependency outside native/deps. Do not upload any native/deps files or native .blend publicly. Their presence is required in protected stage storage, not safe public media. Only safe receipts/artifacts explicitly intended for publication are eligible.
3. Inspect actual native frames/collisions and independently review the factual style/donor/asset/camera inputs and independently sign the still-missing physical proofs listed in spec.json, using the system schemas. Each technical dep must exist; evidence intentionally never claims an unresolved defect PASS. Existing shared canonical Redhead cast-only provider run 53000847590 independently fixed/verified rearward projection (JFX-RH-REAR-01); it is not an episode artistic pass.
4. After independent physical approval and validated locked dependencies, initialize with the existing system. In an actual allocated provider runtime, Root reads matching live repository/run/job workflow identity and plans with that true capacity. A witness-only V1.1 initial scope selects evidence-rich frames, e.g. 13:13 and 125:125 (ordinals, not Blender frame indices).

        python3 "$V" init "$J"
        python3 "$V" runner-partition "$J" "$ROOT_CAPACITY" "$PLAN" --workers 1 --only 13:13 --only 125:125
        python3 "$V" render "$J" --threads 2 --runner-plan "$PLAN" --shard shard-01 --runner-proof "$ACTUAL_RUNNER_PROOF"

   ROOT_CAPACITY, PLAN and ACTUAL_RUNNER_PROOF must refer to this actual authorized job. The optional outbound-only protected native checkpoint uses retain_exact_job.sh with a pinned approved **public** recipient certificate; no owner action or provider key. Only the raw-native/checkpoint container is encrypted, not ordinary authorized visual output. Root may omit this extra archive when exact immutable job bytes are already retained privately. The proof is not synthesized by this recipe and no bypass render path exists. Verify real provider output and exact dependency transport for v1 runner-aggregate/style-witness. Before sharing any independently approved generated picture, keep protected source, native, dependencies and reference comparison transport private. Do not claim a worker-direct output is final.
5. Only after V1.1 QA approves and locks matches against the owner's actual video, author the V1.2 art-only variation and render the whole accepted act through the same partition/receipt process. Full AV is not a V1.1 witness. Subtitle timing is authored draft and has never established acoustic dubbing or clean source separation by itself.

## Current scope
The playback clock is exact from the existing v1 source inspector. Eight persistent cast identities, 35 motivated camera cuts and all 1,458 authored frames exist. Room/park constructed in source, no ready-made setting. There are numeric preflight/recovery checkpoints; stage QA remains pending. Read upstream GITHUB_RUNNERS.md and STYLIZED_STAGES.md for current blocking input schemas.
