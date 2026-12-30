# Teacher S07 R4 current source handoff

Independently passed complete 275-frame visual scene and S06→S07 seam. F1243–1517 inclusive, 4.5833 seconds, 60 fps and 540 × 960. Actual-generated silent preview: production-assets/renders/teacher/scene07-R4-silent.mp4, SHA-256 e103a8da32a3caf4658c215c3ed04c9a6b79ec15ace8b20b4199165a1044ef4f. This is a complete scene picture gate, not final episode/audio approval.

Current scene comprises continuous hallway F1243–1305 (63 native pictures) and current-memory-current office F1306–1517 (212 native pictures). The 15 editable actual stored poses are Hall 1243,1258,1284,1305 and Office 1306,1318,1329,1355,1398,1442,1463,1468,1475,1494,1517. Also included are the two exact approved saved preflight native stages. These are **stored poses**, not one fully keyed Blender timeline; the supplied two coherent production generators rebuild all 275 native frames, preserving approved stock roles, exact physical geometry and event causality. The office R4 memory-camera and head pose corrections are replayed by the current generator starting from the approved unchanged office preflight. No rejected source variants are included.

The true same prior staircase, nine physical landed pages and right-hand phone are retained from approved S05 R5. The office uses original local authored room, furniture, custom hollow ceramic mug with attached genuine handle, liquid mesh, physical mouth drip, chest stains, dynamic 3D coffee droplets and scalp glint. The same mug and character models remain across present, memory and return. No source-photo textures are used. The original deterministic walnut texture and authoring script are supplied; existing canonical C6 geometry/costume and source licenses remain same-project dependencies, not new blanket off-project rights.

Raw original MISC rasters including inactive expressions, face aliases, original reference photos/video/audio, source-paired comparison media and internal paths are excluded. Every required official MISC state is retained as exact numbered SHA-pinned scalar-color placeholder, and active/inactive fake-user state is preserved. Local authorized reconstruction only; do not publish the fully restored raster copies.

## Restore the current editable source
Python 3, Zstandard CLI (128 MiB decode window), Blender 4.3.2, Pillow, NumPy, FFmpeg and local licensed DejaVu Sans Bold.

    python3 scripts/restore_transport.py --group scene07 --output .
    blender --disable-autoexec -b native/S07_Office_1468.blend --python-exit-code 97 --python scripts/render_stored_pose.py -- --misc-dir "$MISC_DIR" --output local-preview/F1468.png

MISC_DIR is the original user-authorized extracted canonical textures/Misc directory from project pin 80a4d152e7f34c38513b5b0d8279552b41dc468f. The restore script checks exact authorized source texture SHA before computing each original numbered expression's float/alpha composite and preserving required inactive fake users. It writes the restored local file separately.

## Replay the complete scene
Start with published verified Teacher C6 base replay, its pinned repository in `repo/`, the approved local restored C6 cast and project-authorized MISC. Overlay this package's `replay/teacher/scene07_work/` and `replay/teacher/misc_preflight.py` into that base. Prepare the two exact authorized-rehydrated saved preflights into the replay-local output tree:

    blender --disable-autoexec -b native/S07_Hall_Stage_First.blend --python-exit-code 97 --python scripts/relink_project_misc.py -- --misc-dir "$MISC_DIR" --output replay/teacher/scene07_work/scene07_r4/S07_Hall_Stage_First.blend
    blender --disable-autoexec -b native/S07_Office_Stage_First.blend --python-exit-code 97 --python scripts/relink_project_misc.py -- --misc-dir "$MISC_DIR" --output replay/teacher/scene07_work/scene07_r4/S07_Office_Stage_First.blend

Now execute these from the base replay root:

    blender --disable-autoexec -b --python-exit-code 97 --python replay/teacher/scene07_work/hall_insult_r2.py -- full scene07_r4
    blender --disable-autoexec -b --python-exit-code 97 --python replay/teacher/scene07_work/principal_office_r4.py -- full scene07_r4
    python3 replay/teacher/scene07_work/scene07_post_actual.py scene07_r4

Each full mode checks every applicable native geometry row while rendering the coherent native sequence and editable checkpoints: 63 hallway frames and 212 office frames. Guard mode checks the same full ranges without rendering; snap mode performs the same complete geometry guards and current 15 native sample pictures only. Both generators require the exact saved stage and current original active/inactive MISC map; rejected historical preflight modes are disabled. The caption compositor applies motivated original memory grading only F1355–1441, retaining raw wardrobe, skin, light and material colors; no secondary guide passes or source footage layers needed.

## Verify loaded original stock geometry, physical contacts and prior scene continuity
Restore the exact approved previous S05 R5 final staircase F1102 listed in DEPENDENCIES.json from its published transport, and rehydrate locally:

    blender --disable-autoexec -b /path/to/restored/Teacher-S05-R5/native/S05_Paper_1102.blend --python-exit-code 97 --python scripts/relink_project_misc.py -- --misc-dir "$MISC_DIR" --output replay/teacher/scene05_work/scene05_r5/snapshots/S05_Paper_1102.blend
    blender --disable-autoexec -b --python-exit-code 97 --python replay/teacher/scene07_work/actual_s07_native_support.py -- scene07_r4

The native support tool checks the original R6 donor SHA from the existing canonical repository and all fifteen actual saved poses, valid immutable role IDs, exact rest part geometry/stock pivots, original stock neck and shoulder interfaces, same staircase and paper poses, same phone mount, original office physical stage continuity, actual hip/chair and feet/under-desk supports, genuine mug handle or desk support, and present-memory-return ownership. Use the prior manifest SHA and native member SHA from DEPENDENCIES.json; do not substitute a rejected stage.

## Verified portable backup and replay
All seventeen portable native members were checksum-restored. Private raw-binary audit confirmed the original facial raster payloads are absent (two original states in each Hall file and five in each Office file), no unrecognized head slots, all required fake users retained and no hidden private path fragments, source media or linked libraries. All fifteen freshly reopened authorized-rehydrated pose renders matched the production raw RGB exactly. Independent source replay from the two restored saved stages regenerated every one of the fifteen checkpoint raw pictures identically, plus all 275 native geometry guard rows (63 Hall and 212 Office): zero listed body/environment, unrelated stock pair, phone/cup wrong contact, actor-crossing or camera containment flags. The original mug remains on its verified desk during all 87 memory frames, otherwise on the same original left stock arm; 30 frames contain actual authored visible three-dimensional droplets. The true physical support audit from regenerated actual packed scenes passed: 70 same original Hall meshes, all nine identical prior paper world poses, original right-hand phone mount, both planted soles with zero XY drift and maximum real landing gap 1.26e-6 native units; same 82 office meshes throughout current/memory/return and every sampled chair/footrest grid with 1681 near-contact rays. The existing licensed/authored rig and skin assignments are unchanged. The procedural walnut script reproduced the exact texture SHA in DEPENDENCIES.json. Recomposition of all 275 existing actual native pictures with the deterministic memory grade and captions reproduced the published MP4 byte-for-byte. This is verified editable source and full geometry replay, not a second complete full-frame visual rerender or audio/owner signoff.
