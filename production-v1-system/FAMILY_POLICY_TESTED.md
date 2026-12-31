# Jax Family language, audio provenance and GitHub-only orchestration — current test evidence

2026-12-31, new policy. Test-only synthetic 96×160 geometry and numeric PCM signals, no production video, real characters, spoken voice, music or SFX generated. No actual GitHub Actions run or claim of capacity/billing/provider authorization.

## English and casting

```sh
python3 production-v1-system/style_smoke_test.py /tmp/family-policy-fixture-new
python3 production-v1-system/runner_smoke_test.py /tmp/runner-policy-fixture-new /tmp/family-policy-fixture-new/v12-recovered
python3 production-v1-system/smoke_test.py /tmp/legacy-fixture-new
```

- Actual native fixture: 8 source frames @60→4 output @30, explicit role swap, exact `Redhead` registry ID/case. V1.1 2 actual native/source witness images then locked stage, V1.2 art-only change, clean checkpoint restore, 4 actual output frames. Fixed state hash across revised stages: `912c1f6811e0c620d4bf355126875be20d9734d25f54f1dce74bd1a4ce3bad63`. Synthetic actor IDs/metadata only, not real family-model/wardrobe certification.
- 27 integration negatives passed: implicit role swap, older/younger donor confusion, wrong family main, new VI language, repeat Teacher recast, wrong actual role location, missing specialized asset search, skin/hair recolor, tint-only wardrobe, V1.2 camera/motion/wardrobe drift, missing/unreviewed actual collision/occlusion proof, wrong voice language, synthetic-to-production misuse, procedural code music, missing provenance, false mixed parity, unverified leakage block, stale scene proof, altered mix, subtitle out of duration, repeated issue identity, unchanged fix, producer self-pass. Separate direct provenance negative for code-generated Foley/SFX rejected as well.
- English script/subtitle/voice policy and actual locked script SHA validated. Historic VI language test passes only via explicitly historic fixture scope, same-episode authorization ref and old system pin; test-only, no user audio generated. Numeric test signals have production_audio_eligible=false, fixture_test_only=true; unbound check cannot grant production use. Actual English subtitle text burnt into fixture frames: no-caption decoded SHA `2678ec64d48afaa6bf78cdbc2136283e0136689b8fc9872677a443547f7bf129` differs from final English-captioned SHA `ff4213a9958742a07d7c7687eba8cde0e11caa3cadb2d3afd1b939fc900b08de`. Mute and muxed AV decoded picture SHA identical, 4 frames and 6400 presentation samples/channel exact. No real language/VO/music perceptual attestation.

## GitHub-only scheduling

Offline orchestration fixture reused four already-rendered test PNGs; two **simulated** GitHub shard receipt contexts with disjoint core and common ordinal. Aggregator checked raw hashes, exact common RGB witness, merged core only and verified all four RGB matched the original fixture. Eight rejection cases passed: unapproved/exceeded capacity; overlapping partition; no actual GitHub Actions runtime for production admission; missing provider result; unequal actual RGB witness; repeated/non-independent job; duplicate committed output. Test scripts expressly flag synthetic/non-production; no actual GitHub runner dispatched, and the free-capacity statements in those test fixtures are not real.

Existing direct stylized stage synthetic test [STYLIZED_TESTED.md](STYLIZED_TESTED.md) and legacy exact-source test [TESTED.md](TESTED.md) are historical prior evidence. Current production uses authorized free GitHub runners only, not cloud rendering; if no verified runner capacity, stop and ask. Historical exact/VI files stay pinned, not a new production default. Human/independent QA must confirm whole-source actor identity, actual garment intent/region mapping, script/phonetics, real source/stem/license evidence, hearing and visual quality. Runtime/provenance checkers validate supplied evidence and actual files, do not create attestations of truth, artist approval or actual provider access.

Follow-up: [CINEMATIC_REGRESSION.md](CINEMATIC_REGRESSION.md) records the later rerun after cinematic preflight and environment-classification enforcement, including the new actual-loaded-camera regression, the complete English/stage/audio suite and repeated runner fixture aggregation. Earlier hashes above belong to the prior revision.
