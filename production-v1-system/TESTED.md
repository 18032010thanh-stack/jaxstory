# Recorded local smoke test (synthetic, not an episode)

Historical synthetic recovery evidence, not current production rendering authorization. Production new policy requires free authorized GitHub Actions only; see [family policy tests](FAMILY_POLICY_TESTED.md).

Environment: Blender 4.3.2, actual cloud CPU Workbench in a Linux workspace; two threads in each Blender invocation; Python/Pillow and FFmpeg. Test entry point: `python3 production-v1-system/smoke_test.py NEW_OUTPUT_DIRECTORY`.

| Proven on this fixture | Observation |
|---|---|
| Rational source time | 16 actual reference frames at 60 Hz; 8 output ordinals at 30 Hz map to 0,2,4,6,8,10,12,14. |
| Durable-recovery primitives | Retained 2 rendered frames; killed the isolated actual next Blender job after a staged third PNG appeared. Verification ignored the aborted batch. Restored separate directory by its manifest digest and rendered only remaining 6. Initial 2 PNGs unchanged. A repeat checkpoint of identical files added zero objects. |
| Changed native revision | Only final cube pose changed. Independent fresh check of ordinal 0 gave exactly matching RGB; copied 6 unchanged PNGs with carry provenance and freshly rendered changed ordinal 7. Complete scene playback file rendered/decoded; not an art sign-off. |
| Fail closed | Existing job lock, wrong snapshot digest, missing PNG, invalid PNG, changed declared dependency, corrupted checkpoint object, different state in requested carry, missing fresh witness all rejected. |
| MP4 transport | 8 true 96×160 synthetic frames at exact CFR 30, silent and muxed AV decoded picture hashes identical; 48 kHz stereo AAC exactly 12,800 presentation samples/channel, decoder tail padding 512 samples. |

Two initial frames (load, rendering, receipt) took 5.812 s, six on resume took 7.140 s once, not a capacity/throughput estimate for 1080p. The fixture is intentionally small; real episode, rigs, VFX, GitHub Actions runner, multilane throughput, production storage quota and long-term retention, license clearance, manual visual/physical/story checks and acoustic listening were **not** tested in this smoke. Do a restore from independently downloaded authorized storage and scene QA before using that store/jobs for production. No V1 or V2 production scenes were changed.

## External storage round trip

The separate test archive contained only synthetic native/code identity and two committed frames, no real user inputs. The connector stored it in private Library, then materialized the exact saved version into a new readback directory. Entire archive compared byte-for-byte with the original (102,326 B, SHA-256 `405ae92b225c446d30c3e2e2342cdcd3e12e2a68251f1fcc7008a4a1a9254e97`). The readback store contained 10 expected files/objects in the manifest, snapshot SHA-256 `247f2352ab2067d0e8e0f14b11ecab39a8507a35d16a683ae41b0a1257f388cc`. Restored the archive to a fresh job folder and deep-decoded/hash verified 2/8 exact, six ordinal slots still missing as expected. This tests an actual provider upload/readback, not an estimate of provider quota, production retention or recovery across cloud-machine replacement. No private provider ID in this repository.

The independent Library-readback restored job then rendered only 6 missing ordinals in 6.695 s and deep-verified all 8; all 8 decoded RGB hashes matched the original local recovery result. Newly rerendered PNG bytes can differ due to container metadata; the first two carried committed PNGs were byte-identical. No cluster throughput or live episode render was inferred.
