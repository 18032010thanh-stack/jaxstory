# Teacher S06 R6 current source handoff

Independently passed whole 140-frame visual scene and S05→S06 seam. F1103–1242 inclusive, 2.3333 seconds at 60 fps, 540 × 960. Published actual-generated silent preview: production-assets/renders/teacher/scene06-R6-silent.mp4, SHA-256 1b82c5adc3f9b79336e97debc43d479a609b0b8ef33db10ff7daf8b81c402af0. Source work was kept coherent across the complete scene: R6 retained the first 90 frames exactly and updated only its final 50 camera frames. This is a visual scene gate, not an owner-approved complete episode or final audio/output.

Six editable stored native poses F1103, 1140, 1191, 1192, 1215, 1242 and one exact approved stage/preflight native source are included. These are **stored poses**, not a multi-frame Blender animation timeline. The current authored generator replays all 140 frames starting from the actual saved preflight and exact approved original shoulder quaternion/camera track, not recreating the actors or copying source frames. The existing original classroom, eleven seated pupil roles, their 66 original parts and immutable scales are preserved; six newly exposed practical chair elements use original authored geometry. No new third-party prop source is required. Original C6 actor geometry, rest poses, head UVs and authorized MISC states are unchanged. Same authorized canonical source pin, not a grant of independent third-party redistribution rights.

All raw original MISC raster data (including inactive states), unlicensed face aliases, reference media or source-paired footage, and hidden private paths are excluded. The 13 actual required face state records (12 roles and Lead's additional state) retain exact IDs and canonical SHA metadata; they are scalar-color placeholders until restored locally. Their fake-user states are preserved so expression changes survive the preflight reopen. No unrelated audio or music included.

## Restore the six poses and saved preflight

Python 3, Zstandard CLI (128 MiB decode window), Blender 4.3.2, Pillow, FFmpeg and local authorized DejaVu Sans Bold.

    python3 scripts/restore_transport.py --group scene06 --output .
    blender --disable-autoexec -b native/S06_Protest_1215.blend --python-exit-code 97 --python scripts/render_stored_pose.py -- --misc-dir "$MISC_DIR" --output local-preview/F1215.png

MISC_DIR is the original user-authorized extracted canonical textures/Misc directory from the project pin 80a4d152e7f34c38513b5b0d8279552b41dc468f. The local relink script checks every source texture's SHA, restores exact original float/alpha-composite states, preserves inactive fake users and writes only to a separate local output. Never commit rehydrated files. The speaker/face logic uses the numbered authorized MISC maps, not invented face artwork.

## Rebuild all 140 native frames
Use the published approved Teacher C6 base replay package with the canonical repository checked out to the exact pin in its `repo/` directory, authorized MISC pack, and locally rehydrated C6 cast. Overlay this package's `replay/teacher/scene06_work/` and `replay/teacher/misc_preflight.py` into that base. The provided current trajectory table is checksum-locked. If a different output directory/version is used, copy the exact approved table and rehydrated preflight there first. Prepare the current preflight into the replay directory:

    blender --disable-autoexec -b native/S06_Stage_First_Native_Preflight.blend --python-exit-code 97 --python scripts/relink_project_misc.py -- --misc-dir "$MISC_DIR" --output replay/teacher/scene06_work/scene06_r6/S06_Stage_First_Native_Preflight.blend

Replay only the current production version; historical solve/patch modes are disabled and missing exact stored preflight/donor/gesture dependencies fail closed. From the base Teacher replay root:

    blender --disable-autoexec -b --python-exit-code 97 --python replay/teacher/scene06_work/lead_protest_scene_r6.py -- guard scene06_r6
    blender --disable-autoexec -b --python-exit-code 97 --python replay/teacher/scene06_work/lead_protest_scene_r6.py -- fullsnap scene06_r6
    python3 replay/teacher/scene06_work/scene06_post_actual.py scene06_r6

Fullsnap renders all 140 native frames and saves all six editable checkpoints in one persistent Blender scene. Snap mode renders the exact sample six. The public replay reads the canonical Jax R6 stock donor JSON directly from the pinned repository, SHA checked; it does not include a duplicate donor. The actual preflight validates 72 unchanged original stock parts and required active and inactive MISC hashes. For the additional real physical support and prior classroom continuity check, restore the exact S03 original classroom F577 listed in DEPENDENCIES.json from prior published R7 (retained byte-identical by R9), and rehydrate locally:

    blender --disable-autoexec -b /path/to/restored/Teacher-S03-R7/native/S03_Classroom_0577.blend --python-exit-code 97 --python scripts/relink_project_misc.py -- --misc-dir "$MISC_DIR" --output replay/teacher/scene03_work/scene03_r9/snapshots/S03_Classroom_0577.blend
    blender --disable-autoexec -b --python-exit-code 97 --python replay/teacher/scene06_work/actual_s06_shared_stage.py -- scene06_r6

Use the prior manifest/member SHA in DEPENDENCIES.json. This loaded-geometry guard checks prior unchanged environment geometry, other eleven role poses, two dense plantar support grids from real floor ray casts, original neck interface, and current face states. The current main guard evaluates all 140 native frames for environment, cross-actor and stock-body intersections, planted sole support and camera containment. No user reference images or source footage layers are needed by either replay operation.

## Verified portable backup and replay
All seven portable Blender files restored to their exact transport SHA-256. File audit found no complete original packed MISC raster payloads (14 distinct source payloads in the preflight, 13 in each of the six actual poses), no raw head aliases, media, linked libraries, embedded texts or internal path remnants. Every portable active/inactive facial slot was a uniform scalar-color placeholder with its exact original ID, source SHA and retained fake-user state. After authorized local rehydration, all six fresh restored actual raw renders matched production RGB exactly. The replay rebuilt the six snapshots independently from the rehydrated saved preflight, and all six regenerated raw renders also matched actual RGB exactly. Reopened all 13 active/inactive required official MISC states and all 72 original stock parts, regenerated all 140 native physical guard rows with zero environment, other actor, stock-body or camera-inside-solid flags and zero planted-sole drift. The prior S03 classroom member hash matched, and all six regenerated loaded snapshots retained exactly the same 284 original visible classroom meshes and 66 seated pupil parts; dense floor support minimum 1655 parquet hits per sole (1681 rays per grid), zero planted drift. The actual-only caption and encode reconstructed all 140 existing native frames into the exact published MP4 byte-for-byte. This verifies editable source/reconstruction and full geometric replay, not a second complete visual render of every frame or audio/owner final signoff.
