# Teacher S04 R4 native visual baseline
**Independent whole-scene picture PASS** of source-native F578–780, 203 frames / 3.38333 seconds, 540 × 960 / 60 fps. Current actual-only silent preview: production-assets/renders/teacher/scene04-R4-silent.mp4, SHA-256 991f27e9827efcf62a6f1a8c2afc3371bdb6d6bc28f9d0f25b51f2d0c5bcdf3c. S03 earlier bathroom correction has been reopened by owner; recheck S03→S04 continuity after that correction. R4 scene source is retained as the independently technically passed S04 baseline, not an owner-approved whole episode, audio pass or final 1080p30 export.

Twelve native editable **stored pose snapshots** are included (rather than complete native animation timelines):
- Hallway actual connected stair/phone scene: F578,602,629,643,671 (94 generated native frames in full replay).
- Ordinary school exterior: F672,711,725,742 (71 generated native frames, actual physical Cycles render plus same-native Workbench guide).
- Classroom chorus: F743,757,780 (38 generated native frames).

All pre-existing approved C6 role IDs, original stock R6 rest geometry, pivot hierarchy, costume and existing school/classroom architecture are retained. The known original donor asset provenance is the user's existing canonical project pin, not an independent third-party license grant. Original MISC facial raster payloads are absent; only neutral color and numbered SHA-pinned face relink metadata are retained. No raw reference imagery, source video/audio or comparison boards are bundled.

## Restore and preview
Python 3, Zstandard CLI, Blender 4.3.2, NumPy/SciPy/Pillow for the actual-only grade, FFmpeg and local licensed DejaVu Sans Bold required.

    python3 scripts/restore_transport.py --group scene04 --output .
    blender --disable-autoexec -b native/S04_Hall_0602.blend --python-exit-code 97 --python scripts/render_s04_pose.py -- --misc-dir "$MISC_DIR" --output local-preview
    blender --disable-autoexec -b native/S04_School_0711.blend --python-exit-code 97 --python scripts/render_s04_pose.py -- --output local-preview

The outdoor school has no visible or loaded actor roles and its actual guide uses Blender built-in Default studio light (do not substitute ClassScreenSoft for this guide). Hall and chorus use the approved custom studio light. The MISC_DIR for local authorized restoration is the original extracted canonical textures/Misc folder from pin 80a4d152e7f34c38513b5b0d8279552b41dc468f. Every source PNG SHA is checked. Keep rehydrated texture copies local.

## Full 203-frame replay
Start with the prior Teacher base C6 replay, original authorized canonical dependencies and rehydrated C6 cast. Overlay the published Teacher S1 R4 source (guided_denoise.py and required previous scene data), Teacher S3 R7 source (singing_fx.py), and this package's replay/teacher/scene04_work/ folder into that same replay layout. Restore the native S1 R4 F239 exterior pose and S3 R7 F577 classroom pose from their existing published archives. These preserve the exact physical school and classroom. Rehydrate those two poses in the original replay-relative folders:

    blender --disable-autoexec -b /path/to/restored/Teacher-R4/native/S01_Yard_0239.blend --python-exit-code 97 --python scripts/relink_project_misc.py -- --misc-dir "$MISC_DIR" --output replay/teacher/scene01_work/scene01_r4/snapshots/S01_Yard_0239.blend
    blender --disable-autoexec -b /path/to/restored/Teacher-S03/native/S03_Classroom_0577.blend --python-exit-code 97 --python scripts/relink_project_misc.py -- --misc-dir "$MISC_DIR" --output replay/teacher/scene03_work/scene03_r7/snapshots/S03_Classroom_0577.blend

From the base Teacher replay directory:

    blender --disable-autoexec -b --python-exit-code 97 --python replay/teacher/scene04_work/hallway_scene_full_stair_r4.py -- guard scene04_r4
    blender --disable-autoexec -b --python-exit-code 97 --python replay/teacher/scene04_work/school_reaction_scene_r2.py -- guard scene04_r4
    blender --disable-autoexec -b --python-exit-code 97 --python replay/teacher/scene04_work/class_chorus_scene_final_s4.py -- guard scene04_r4
    blender --disable-autoexec -b --python-exit-code 97 --python replay/teacher/scene04_work/hallway_scene_full_stair_r4.py -- full scene04_r4
    blender --disable-autoexec -b --python-exit-code 97 --python replay/teacher/scene04_work/school_reaction_scene_r2.py -- full scene04_r4
    blender --disable-autoexec -b --python-exit-code 97 --python replay/teacher/scene04_work/class_chorus_scene_final_s4.py -- full scene04_r4
    python3 replay/teacher/scene04_work/school_grade_actual.py scene04_r4
    python3 replay/teacher/scene04_work/scene04_post_actual.py scene04_r4

The modern physical stair includes the same complete connected 12-rise geometry; this is not a decorative floating staircase. The two authored phone screens are original material arts. The school exterior removes only obsolete metaphor/actors, uses exactly the same established actual school architecture and real geometry for flock and roof puffs. The chorus uses the same 12 original approved role meshes and numeric collision-checked original arm paths. All 109 prior school/chorus native frames are retained unchanged in the R4 stair-only correction. No isolated key pose has been represented as a complete scene. Numerical original shoulder seam contacts and stock-cast continuity guards remain in source. No source footage/audio or source-side comparison is needed to build the actual scene.

## Verified native package
All twelve native stored poses checksum-restored; original packed face raster payloads absent, including dormant prior cast images in the actor-free school, and all used head textures are neutral until local relinking. All 12 freshly restored native raw renders match the original RGB exactly. All four same-school guides and four independently recomputed image grades also match exactly. The public replay rebuilt all five hallway, four exterior and three chorus sample poses from restored approved dependencies. Actual-only 203-frame post-composition and encoding recreated the published silent preview byte-identically. This is verified native backup/replay evidence, not a new owner approval, whole-scene 203-frame rerender, or audio signoff.
