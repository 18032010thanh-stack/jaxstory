# Teacher S03 R9 owner-requested bathroom correction
Current R9 complete narrative scene independently passed picture review and both adjacent seams (S02 R8→S03 R9, S03 R9→S04 R4). Native F400–577 inclusive, 178 frames at 60 fps (2.9667 seconds). Actual-only published silent proof: production-assets/renders/teacher/scene03-R9-silent.mp4, SHA-256 7b90e533cd41bd685e497081988d31c4bec0fccb8ca3e9d62588e767bc846de8. Not an audio or whole-episode final and not a separate owner approval claim.

The four replaced native stored bathroom poses (F400/437/462/511) and the production generator for all 112 corrected native frames are in this incremental package. They are pose snapshots and not a multi-frame animation timeline. The earlier R7 physical classroom F512–577 is completely unchanged: original five packed pose files, all 66 actual original native PNGs and all 66 actual composited PNGs are byte-identical across R7 and R9. Its previously verified portable files are referenced by exact SHA in DEPENDENCIES.json, not rebundled. This avoids duplicating tens of megabytes and preserves the actual prior classroom model and motion.

Owner-directed corrections: two coherent physical private stalls rather than an incorrect wider arrangement, real orthogonal corner/ceiling and physically larger tiled floor, camera calibration from precise geometric landmarks, actual centered fixtures and source-proportion smaller hollow paper roll, and independent multicolor 3D decorative singing icons. Same approved Davis C6 body, original pivot/mesh and face state; genuine physical support and collision guards on the whole bathroom range. No melody or audio, video stills, raw source references, or slide projections are used. Original MISC raster bytes are not public: only neutral face materials and exact per-expression local restore IDs/SHA. Canonical original donor/model provenance remains the existing user-designated project pin, not a new off-project license grant.

## Restore both current and retained native pose files
Use Python 3, Zstandard CLI, Blender 4.3.2, Pillow, FFmpeg, and local DejaVu Sans Bold. The previous Teacher S03 R7 package and this new R9 package are both required to obtain all nine native poses. From this directory:

    python3 scripts/restore_transport.py --group bathroom-r9 --output ./restored-r9
    python3 /path/to/Teacher-S03-R7/scripts/restore_transport.py --group scene03 --output ./restored-r7
    python3 scripts/restore_retained_classroom.py --prior-release /path/to/Teacher-S03-R7 --prior-restored ./restored-r7 --output ./restored-r9
    blender --disable-autoexec -b restored-r9/native/S03_Bathroom_0462.blend --python-exit-code 97 --python scripts/render_stored_pose.py -- --misc-dir "$MISC_DIR" --output local-preview/F462.png

Only the five SHA-locked classroom files are copied from the previous restored group; do not copy its older bathroom files over the correction. MISC_DIR is the authorized extracted canonical textures/Misc directory from existing project pin 80a4d152e7f34c38513b5b0d8279552b41dc468f. Original texture bytes are locally restored only after SHA checks and must remain local.

## Complete dependency-pinned full-scene replay
Prepare the base Teacher C6 replay with prior approved project assets exactly as specified in the R7 handoff. Its existing same-source classroom uses the unchanged R7 classroom speaker generator and the exact prior S1 R4 classroom F108 restored locally into the base replay path. Keep the authentic canonical faces local. Overlay this package's replay/teacher/scene03_work/ onto the base after the R7 source overlay; the unchanged singing_fx.py and stable classroom generator from R7 remain dependencies.

In the base replay directory:

    blender --disable-autoexec -b --python-exit-code 97 --python replay/teacher/scene03_work/bathroom_scene_owner_r9.py -- guard scene03_r9
    blender --disable-autoexec -b --python-exit-code 97 --python replay/teacher/scene03_work/bathroom_scene_owner_r9.py -- fullsnap scene03_r9
    blender --disable-autoexec -b --python-exit-code 97 --python replay/teacher/scene03_work/classroom_speaker_scene_final_s3.py -- full scene03_r9
    python3 replay/teacher/scene03_work/scene03_post_actual.py scene03_r9

The corrected bathroom fullsnap regenerates native pictures and four pose checkpoints in one process. The unchanged 66 classroom native images may be copied byte-for-byte from an existing local verified prior R7 render instead of rerendering them. The actual-only post recreates caption timing for all 178 frames. Review actual whole-scene visual continuity and both seams after any new correction; do not independently approve individual frames/cuts.

## Verified incremental backup
All four new bathroom files SHA-restored; only five manifest-pinned R7 classroom members were copied by the checked dependency restore helper. All nine native files were audited for absence of original packed face payloads and inactive path fragments. All four newly restored bathroom samples and all five retained classroom samples are RGB-exact to actual R9. The new public generator independently rebuilt the four spot-check poses, produced an exact fresh F400 raw render and ran all 112 native bathroom physical guards with no flagged environment/self-body/held-roll/camera intersections. All 178 actual-only composited PNGs reconstructed byte-for-byte. The re-encoded local H.264 file differs in 22 compressed bytes from the archived original, but all 178 decoded RGB24 frames match exactly (full decoded stream SHA-256 8d5aed0c6093c4004af25bcf1c6182d9b9caf142db0959723bb58378194fdaf7). The published original MP4 remains the authoritative byte checksum.
