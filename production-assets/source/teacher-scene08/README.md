# Teacher S08 R2 current source handoff

Independently passed all 164 native visual pictures F1518–1681 and S07→S08 seam. 2.7333 seconds, 60 fps, 540 × 960. Current actual-only silent preview production-assets/renders/teacher/scene08-R2-silent.mp4, SHA-256 0793ec473a1c55dda0d44d7467f4af61b6a17765ab53c189608d4407619db816. Completed visual scene gate, not final episode/audio signoff.

This release contains 13 actual editable stored native poses F1518,1545,1559,1560,1586,1608,1609,1616,1624,1632,1642,1653,1681 and the exact saved current stage/preflight. These are **stored poses**, not a fully keyed multi-frame native timeline; the current generator rebuilds all 164 pictures from the actually verified saved first-stage. Previous S07 R4 hallway F1305, original Davis C6 stock rig, six original stock parts, wardrobe UVs, head/hair, root, same nine landed pages, right-hand phone and original live mic/actual LED remain unchanged. The story-specific complexion transition changes skin material only, not original expression geometry, outfit, hair or character type. The genuinely attached four authored 3D sweat beads have exact actual local surface anchors retained in preflight and numeric proof. No new downloaded prop/source photography or reference-frame compositing.

## Strict original facial-raster and explicit complexion boundary

The original authorized official MISC rasters (including base inactive states and all 17 story-specific derived official-alpha complexion rasters) are **not included** in the public backup. All original/derived facial image data is replaced by uniform scalar-color placeholders, with exact numbered original source hash, fake-user state, source matte, approved original-to-target skin linear interpolation step, and exact official base/derived image-name mapping. Every original official expression remains linked to the same original head and immutable UV. Five base numbered MISC states are required (82,76,118,102,20), plus 16 skin-only interpolation variants of MISC102 and one final-step MISC20 variant. The local authorized reconstruction uses the exact original pinned PNG/alpha, checks source SHA, interpolates original skin to `[.78,.88,.68]` in float32 linear values by step/16, reuses official expression ink and alpha, and checks the stored matte and exact named map before reconstruction. Do not commit the rehydrated original or derivative facial raster bytes.

The actual original authored wardrobe arm atlas remains pinned to the earlier published approved own-asset source in DEPENDENCIES.json. Sixteen original authored derived arm atlases, numeric mask evidence and source-only regeneration recipe are included. Only two exact authored skin RGB regions change. White cloth and gray cuff do not change. No original face pixels are present in the arm-atlas recipe or its outputs. Original canonical asset usage is same authorized project pin, not a blanket independent third-party rights grant. No audio, source reference images/video/audio, source-vs-actual comparisons or private metadata paths are included.

## Restore current poses and saved stage
Python 3, Zstandard CLI (128 MiB decode window), Blender 4.3.2, Pillow, NumPy, FFmpeg and local licensed DejaVu Sans Bold.

    python3 scripts/restore_transport.py --group scene08 --output .
    blender --disable-autoexec -b native/S08_Realization_1624.blend --python-exit-code 97 --python scripts/render_stored_pose.py -- --misc-dir "$MISC_DIR" --output local-preview/F1624.png

MISC_DIR is the original user-authorized extracted canonical textures/Misc directory from project pin 80a4d152e7f34c38513b5b0d8279552b41dc468f. Preserve fully rehydrated material states privately, never upload raw MISC/complexion variants.

## Rebuild the 164-frame complete scene
Use the existing published Teacher C6 base replay, exact pinned repository in its `repo/` directory, local authorized rehydrated C6 cast and original official MISC. Overlay this package's `replay/teacher/scene08_work/` and `replay/teacher/misc_preflight.py` onto the base. Prepare exact original saved current stage:

    blender --disable-autoexec -b native/S08_Hall_Stage_First.blend --python-exit-code 97 --python scripts/relink_project_misc.py -- --misc-dir "$MISC_DIR" --output replay/teacher/scene08_work/scene08_r2/S08_Hall_Stage_First.blend

Then from the base replay root:

    blender --disable-autoexec -b --python-exit-code 97 --python replay/teacher/scene08_work/teacher_pallor_reaction_r2.py -- full scene08_r2
    python3 replay/teacher/scene08_work/scene08_post_actual.py scene08_r2

Full mode evaluates 164 native geometry and actual material-state checks, renders all 164 native pictures and stores all 13 checkpoints. Snap checks the same full 164 native physical rows but renders only the exact 13 sample pictures. Guard checks all native physical rows without rendering. The current preflight must exist and every original active/inactive state must be genuinely present/packed; historical preflight and anchor solving modes are disabled for current exact replay. The current source preflight already holds the final actual surface anchors and all 17 derived authorized local facial state mappings; no new fictional face artwork or source image layers are used.

### Original wardrobe skin-only regeneration and loaded physical verification

The exact existing authored prior arm atlas path and SHA are in DEPENDENCIES.json. To rebuild just the approved arm palette (never writes into the released originals):

    python3 replay/teacher/scene08_work/art/skin_only_arm_palette.py --original replay/teacher/wardrobe/davis_arm.png --output local-preview/arm-palette

To additionally verify the exact prior actual hallway/phone/LED/root/nine-laydown-pages and source facial alpha composition in all native stored poses, restore exact prior S07 F1305 member using the prior manifest SHA and source member SHA in DEPENDENCIES.json. Locally rehydrate into the actual prior replay-relative path:

    blender --disable-autoexec -b /path/to/restored/Teacher-S07-R4/native/S07_Hall_1305.blend --python-exit-code 97 --python scripts/relink_project_misc.py -- --misc-dir "$MISC_DIR" --output replay/teacher/scene07_work/scene07_r4/snapshots/S07_Hall_1305.blend
    blender --disable-autoexec -b --python-exit-code 97 --python replay/teacher/scene08_work/actual_s08_native_support_palette.py -- scene08_r2

The actual packed support and palette audit checks exact original body geometry/rig and canonical donor hash, original actual hallway/wardrobe identity and shared arm material, real phone and wearable red LED, dense true landing sole support, exact prior page poses, original neck interface and four genuine sweat-surface attachments. It regenerates all 17 official authorized face-composite states **in local memory only** for numerical verification, including exact preservation of fully opaque original expression ink. It does not store the official raw source images or publish them.

## Verified portable backup and replay
All fourteen native members restored to exact transport SHA. Strict private raw-binary scan of each found all 24 original/derived facial payloads absent (including the five required base states, two prior approved inactive legacy states and all 17 original-alpha story-specific variants), 24 uniform ID/authorized source SHA scalar-color placeholders, retained fake users and exact approved interpolation matte mappings. No unknown head raster, hidden path fragment, user source media, linked libraries or embedded original source/derivative face payload. All thirteen fresh authorized local restored samples and thirteen independently regenerated current source samples matched actual production RGB exactly. Local loaded all seventeen official alpha variants from the physically saved source matched independent true authorized composition numerically: maximum RGBA delta 1.1920929e-7 (float precision), fully opaque official expression ink RGB delta exactly zero. All 16 independently regenerated authored wardrobe atlases and mask evidence matched byte-for-byte: each changes exactly 207,360 own authored skin pixels and leaves the remaining 407,040 cloth pixels identical. Original true hair/body, six stock part geometries and nine prior grounded page poses preserved; actual dense physical verification of all 13 current regenerated native checkpoints retained exactly 70 same previous Hall meshes, same root/phone/wearable and unchanged torso/trouser atlases, 1681 true support rays per sole and zero stationary drift. All 164 native geometry guard rows replayed with zero body/environment, nonadjacent stock, phone, wearable or camera-inside-solid flags, same real red LED material throughout, exact 16-step causal pallor transition and 40 actual attached sweat-effect frames (four genuine surface anchors). The actual-only full 164 native captioned MP4 was recomposed byte-for-byte to the published SHA and its entire picture stream decoded successfully. This is verified source/backup and all-frame geometry/material-state replay, not a second complete visual rerender or audio/owner final handoff.
