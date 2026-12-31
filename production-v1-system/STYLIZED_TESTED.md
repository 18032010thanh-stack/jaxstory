# Direct stylized stage: historical measured synthetic integration test

Historical test at system commit 5f257f28e6833b210ae042c80d502872d387d43d, before owner changed default delivery to English and production to GitHub runners only. Numeric test signals were never production audio. Current [family policy tests](FAMILY_POLICY_TESTED.md) supersede language/render policy; do not use the historical VI fixture as a new production default. Use pinned earlier code to reproduce old VI test.

Reproduce from repository root (Linux, Python/Pillow, Blender 4.3.2 and FFmpeg with libass):

```sh
python3 production-v1-system/style_smoke_test.py /tmp/jax-style-new-test
python3 production-v1-system/smoke_test.py /tmp/jax-exact-regression-new
```

Observed test on 2026-12-31, actual Blender CPU Workbench 96×160. This is intentionally tiny, no real characters/source/music/VO and no claim of authentic artist/QA agent performance.

- 8 source frames at 60 Hz mapped to exact 4 output frames at 30 Hz. Actual built donor snapshots, deliberate source-role ↔ target actor swap and role anchors, designed new garment geometry using separate skin/hair/face material slots.
- **V1.1** rendered only two actual native witness frames (source ordinal 0,6), matched to original synthetic input SHA/PTS, not an exact-source film. Native evaluated actor geometry/pose, camera/lens, props and diagnostics collected all 4 frames. Fixture review protocol recorded lock.
- **V1.2** replaced set/book appearance while fixed protected SHA stayed `26e4f5d170d2399417772aa6a98d0295544b9b24f3e69d38e078d964f4cb6f2e`. Restored lock+native+inputs from local checkpoint into clean job and rendered all 4 actual frames. Read review and actual source/render/scene picture receipts before compose.
- **20 negative checks passed:** implicit role swap, wrong actual actor location, missing specialized asset search, skin recolor, hair recolor, old garment tint-only, changed V1.2 camera, changed motion, changed wardrobe, real unreviewed native intersection, missing occlusion check, non-Vietnamese VO contract, mixed source falsely labeled equal, unverified leakage blocking AV, stale/forged scene approval, PCM master altered, long subtitle timestamp, repeat issue ID, unchanged fix, producer self-pass.
- SRT sample Vietnamese text burnt on final picture (actual mute decode SHA `ed27b8c28054f46b8af5ffe3823d3ad0704997923ba0e939f922c03906dead11`, differs from no-caption `2678ec64d48afaa6bf78cdbc2136283e0136689b8fc9872677a443547f7bf129`). Silent and AV decoded pictures exact same as each other; 4 actual 30 fps frames, exact 6,400 presentation samples/channel at 48k, AAC decoder tail padding reported. Synthetic arithmetic PCM stems—not music—match master sum exactly; a one-sample amplitude change in every sample was rejected.
- Prior exact-source test [TESTED.md](TESTED.md) remains relevant: actual native interruption/resume, validated partial chunks, bounded carry, real external Library round trip. New styled test is distinct; local styled checkpoint restore only. Old job locks must use pinned old tools, new legacy exact jobs still use receipt/carry/restore/compose.

Limitations: donor identity/classification and shader region semantics, valid Misc expressions through the whole narrative, actual outfit style, stage-appropriate acting, collision intent, lip/voice/gag timing, language quality, music/SFX stem independence and rights, perceptual listening and human quality still require independent manual/agent QA. Collector checks actual per-frame state and locks whole cast/camera/prop motion; donor protected region comparison is the sampled native state, plus stage-level full-motion review, not a generic skin/garment segmentation model. BVH and support/camera samples are diagnostics, no universal physical PASS. No runtime/quality claim for 1080p production or GitHub Actions, no real episode, no new master prompt, no modification of old V1/V2. No user/private production data committed.
