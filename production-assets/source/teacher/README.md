# Teacher C6 and S01 R3 editable handoff
**C6 cast is approved; S01 R3 is a historical visual baseline.** The owner reopened the exterior for moving cartoon fire, rope clearance/readability and overbright Davis lighting. No later outdoor build, scene 2, sound, whole episode or V2 is represented here.

- Cast: approved 14 C6 identities, original proven R6 parts and pivots, wardrobe/hair/materials/UVs preserved. The cast file is not an episode timeline.
- Scene: two editable packed pose snapshots, F000 (interior) and F239 (yard), hold exact frame poses. The frame bounds on the Blender scene are not animation data. Use the scripted full scene to recreate all 240 frames; a normal Blender animation render from these pose snapshots will repeat the frozen pose.
- Ground-truth visual preview: `production-assets/renders/teacher/scene01-R3-reopened-baseline-silent.mp4`, SHA-256 `109848c6fbed7bb9d789cc1d3d202390f28365d68b4f96039c0197b2919f715f`, 540 × 960 / 60 fps, 240 frames, no audio. This is not a final export.
- Native files retain packed authored wardrobe and environment materials. **The MISC face rasters are intentionally absent**. Neutral placeholder textures retain the exact material slots and numbered expression metadata, not a substitute face rig. Real states are reconstructed from the authorized canonical texture assets on your computer. Do not publish the rehydrated copies. The FacePanel texture redistribution license is not established by the separate GPL exporter.

**Canonical donor scope:** Exact stock rig and legacy accessory geometry comes only from the already-published, user-designated project pin. Project-source notices are preserved. Some canonical accessory shapes carry game-platform provenance; this package does not assert a separate third-party license or new off-project redistribution rights. No new external unlicensed model was added.

## Restore and inspect
From this package directory use `python3 scripts/restore_transport.py --group cast --output .` and repeat with `--group scene01`. Python 3 and Zstandard CLI are needed to verify and unpack. Existing differing destination files are not overwritten.
Extract the approved project face panel archive already present at [canonical source pin](https://github.com/18032010thanh-stack/jaxstory/tree/80a4d152e7f34c38513b5b0d8279552b41dc468f/handoff/face) to a local working directory. Use the directory that directly contains `texture.0032.png`, i.e. the nested `textures/Misc` directory, as `MISC_DIR`. The relink script refuses a mismatched texture SHA.

```sh
blender --disable-autoexec -b native/S01_Interior_0000.blend --python scripts/render_stored_pose.py -- --misc-dir "$MISC_DIR" --output local-preview/F000.png
blender --disable-autoexec -b native/S01_Yard_0239.blend --python scripts/render_stored_pose.py -- --misc-dir "$MISC_DIR" --output local-preview/F239.png
```

## Rebuild all 240 scene frames
Requires Blender 4.3.2, Pillow for composite and FFmpeg for MP4. In the included replay folder, make the checked-out canonical pin `80a4d152e7f34c38513b5b0d8279552b41dc468f` available as `replay/repo`. Only the pinned branch's staging script, lab template/face data and canonical actor donor are required. Extract the authorized `handoff/face/RbxFacePanelRig_v0.1_MrXen0.zip` and `handoff/face/exporter-773bc81.zip` into `replay/teacher/face/` with their nested folders intact. Keep the canonical assets outside the public export.

```sh
blender --disable-autoexec -b cast/Teacher_C6_EDITABLE.blend --python scripts/relink_project_misc.py -- --misc-dir "$MISC_DIR" --output replay/teacher/cast_c1/Teacher_Cast_C6_candidate.blend
blender --disable-autoexec -b --python-exit-code 97 --python replay/teacher/scene01_work/interior_scene_support_r3_final.py -- full scene01_r3
blender --disable-autoexec -b --python-exit-code 97 --python replay/teacher/scene01_work/yard_scene_r2.py -- full scene01_r3
python3 replay/teacher/scene01_work/scene_composite.py scene01_r3
ffmpeg -n -framerate 60 -start_number 0 -i replay/teacher/scene01_work/scene01_r3/composite/render_%04d.png -frames:v 240 -c:v libx264 -crf 17 -pix_fmt yuv420p -movflags +faststart -an Teacher_S01_R3_local.mp4
```

On Linux, install DejaVu Sans Bold or set `STORYTIME_DEJAVU_BOLD` to its font file for the compositing pass. The replay regenerates native frames; local H.264 builds need not produce a byte-identical video container. Preserve role and pose checks from the cast rig notes. Stable classroom, chair and crowd, camera and material code are authored and included. No user reference media, packaged sound, or native raw face textures are included.

## Verified handoff
Both pose snapshots reopened cleanly in Blender 4.3.2. After local canonical MISC reconstruction, F000/F239 sample renders matched the original raw RGB exactly (maximum channel difference 0). The public source layout and its canonical dependencies also rebuilt all eight spot-check poses in both interiors and yard. The 240-frame full rebuild command is provided; this export verification did not rerender the full scene.
