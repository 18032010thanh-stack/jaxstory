# Teacher S05 R5 current source handoff
Independently passed whole narrative picture and S04→S05 seam. F781–1102 inclusive, 322 native frames / 5.3667 seconds at 60 fps and 540 × 960. Published actual-only silent preview: production-assets/renders/teacher/scene05-R5-silent.mp4, SHA-256 9c72e1a32dde402a21831792bde331df4e98fe7a98a51e6f7d75d25ef72e2ac1. This is a completed visual scene gate, not an owner-approved whole episode, audio signoff or final 1080p30 output.

Twelve editable stored native poses F781,847,901,968,981,982,1005,1008,1027,1038,1066,1102 are included. These are **stored poses**, not a multi-frame Blender animation timeline; regenerate complete scene from the included authored script and exact approved numeric R5 trajectory. The earlier unposted R4 is not included: R5 corrected only 73 late frames and retained the exact 249-frame prefix and first two paper trajectories from the earlier unposted R4 working render. The stable preceding S04 R4 original hallway/stair, phone and original nine pages are reused through the exact published protected native member in DEPENDENCIES.json, not rebundled.

Same canonical project C6 stock R6 rest geometry, pivots, role, costume and texture assignments preserved, not an independent third-party license grant. Raw original face rasters, user reference photos/video/audio, source-vs-actual boards, and hidden private path metadata are excluded. Local authorized expression reconstruction checks all source PNG hashes and retains exact numbered MISC state. No music or Foley is included.

## Restore current native snapshots
Python 3, Zstandard CLI, Blender 4.3.2, Pillow, FFmpeg and local licensed DejaVu Sans Bold. From this package:

    python3 scripts/restore_transport.py --group scene05 --output .
    blender --disable-autoexec -b native/S05_Paper_1066.blend --python-exit-code 97 --python scripts/render_stored_pose.py -- --misc-dir "$MISC_DIR" --output local-preview/F1066.png

MISC_DIR is the original user-authorized extracted canonical textures/Misc directory from project pin 80a4d152e7f34c38513b5b0d8279552b41dc468f. Restore real facial expressions locally only, and keep fully rehydrated raster copies out of the public packages.

## Rebuild the 322 native actual scene frames
Use the adjacent approved base Teacher C6 replay with existing pinned repo, authorized original face pack and rehydrated cast. Overlay this package's replay/teacher/scene05_work/ directory onto that base. Prepare exact S04 prior scene hallway F671 from the already published native transport (see DEPENDENCIES.json). Use the listed prior manifest SHA and native member hash; restore the member locally into:

    blender --disable-autoexec -b /path/to/restored/Teacher-S04-R4/native/S04_Hall_0671.blend --python-exit-code 97 --python scripts/relink_project_misc.py -- --misc-dir "$MISC_DIR" --output replay/teacher/scene04_work/scene04_r4/snapshots/S04_Hall_0671.blend

The replay carries the exact final R5 paper-native matrix table in replay/teacher/scene05_work/scene05_r5/paper_native_collision_solved.json. Its SHA is pinned in DEPENDENCIES.json. Do not substitute the older R4 table or rerun the historical supportpatch/solve modes. Current playback fails closed if this final table is absent. For a different output variant, copy the same approved final trajectory file into that variant's folder first. Run these from the base Teacher replay package:

    blender --disable-autoexec -b --python-exit-code 97 --python replay/teacher/scene05_work/paper_throw_scene_r5.py -- guard scene05_r5
    blender --disable-autoexec -b --python-exit-code 97 --python replay/teacher/scene05_work/paper_throw_scene_r5.py -- fullsnap scene05_r5
    python3 replay/teacher/scene05_work/scene05_post_actual.py scene05_r5

Fullsnap renders all 322 native pictures and all 12 checkpoints in one persistent native scene. Lightweight snap mode has been aligned with production's 12 checkpoint list without changing any scene, pose, trajectory, or rendered-frame logic. The optional actual support/stability scripts and original authored worksheet material are included. The physical guard validates all stock-body/static architecture contact, pages and camera, and the correct causal timing of the grade-A reveal. Same original sheet identity is maintained from attached left hand through actual release, air travel, landing and grade. Final hull-based real support measurements are performed against the actual stage, not guessed floor heights. Prior stable stage and first two landed sheets are retained, while all nine final actual sheet support polygons/centers were rechecked. No hardcoded source footage layers are used.

## Verified portable backup
All 12 current native poses were checksum-restored, strictly checked against the original packed facial raster payloads and internal path fragments, then freshly rendered with authorized local face restoration: every actual raw image matches RGB exactly. The previous staircase manifest/base member and current final trajectory SHA were checked. The public source rebuilt all twelve snapshots, with a fresh regenerated opening F781 and final landing F1102 render both RGB-identical to actual production. Full 322 native geometry guard regenerated without body/environment, stock-body, sheet-body, sheet-environment, sheet-sheet or camera intersection flags, and grade reveal timing matched. All nine actual sheet center/contact support hulls passed regenerated stability verification. The actual-only caption/encode reconstruction from the existing generated native sequence reproduced the published silent video byte-for-byte. This is verified source replay/backup, not a claim of a second full 322-frame visual rerender or owner/audio approval.
