# Teacher S11 R3 current source handoff

Independently passed complete final narrative scene F2154–2358, 205 native pictures (3.4167 s at 60 fps, 540 × 960), and same-revision S10→S11 continuity. Only R3 booth captions moved below the actual ON AIR sign; all 205 native image buffers are unchanged from the physically approved R2 stage. Exact actual-only silent preview: `production-assets/renders/teacher/scene11-R3-silent.mp4`, SHA-256 `5e06e84ed8a4745d696767aea694d742bf9e92fe7185feebcbc4717dcfda5985`. Scene picture approval is not a full episode/audio/owner final approval.

Four genuine native stage generators: 56 classroom F2154–2209 (same original twelve roles, physical speaker crackle rings), 75 booth F2210–2284 (original Principal in prior real booth, supported chair, same attached coffee continuity), 61 hall F2285–2345 (same original Davis pale wardrobe, papers and red live mic, original single phone held through F2313, released from F2314, landed F2324 onward), and 13 harmless independently authored theatrical atmospheric stinger F2346–2358 (original six-sample Cycles with fixed random seed and no imported footage). Twenty-three editable current native pose checkpoints plus four exact approved stage preflights, not a keyed multi-frame .blend animation. Actual authored generator scripts rebuild the entire 205-picture sequence; portable changes are source-only output/replay controls and use of pinned donor instead of private workspace paths. No new externally downloaded asset or source-image overlay.

### Original authorized MISC / complexion

All original and derived official-alpha face raster bytes and legacy aliases are excluded from the published native copies, including inactive retained expressions. Uniform scalar-color placeholders retain exact canonical PNG SHA, original role/UV/head, private authorized local matte/interpolation and fake-user state. S11 hall extends the 21 approved S10 real skin-only face variants with original MISC 28,75,87 at step 16 (24 in total). All must be reconstructed locally from the originally authorized MISC directory using the included helper. Rehydration is private, do not commit recovered face rasters or native output containing them. Actual original references, media/audio and private project metadata are not in this package. The empty theatrical stinger has no actors or textures, only procedural native geometry, atmosphere and lights.

### Restore current editable poses

Python 3, Zstandard CLI (128 MiB decode window), Blender 4.3.2, NumPy, Pillow, FFmpeg, locally installed licensed DejaVu Sans Bold. The original project pin is `80a4d152e7f34c38513b5b0d8279552b41dc468f`.

    python3 scripts/restore_transport.py --group scene11 --output .
    blender --disable-autoexec -b native/S11_Booth_2259.blend --python-exit-code 97 --python scripts/render_s11_pose.py -- --misc-dir "$MISC_DIR" --output local-preview
    blender --disable-autoexec -b native/S11_Stinger_2352.blend --python-exit-code 97 --python scripts/render_s11_pose.py -- --output local-preview

MISC_DIR points to the locally authorized original extracted textures/Misc directory. The stinger has no live faces requiring this dependency. Original current native snapshots: Classroom F2154,2158,2183,2189,2193,2195,2209; Booth F2210,2227,2259,2265,2277,2284; Hall F2285,2306,2313,2314,2318,2324,2345; Stinger F2346,2352,2358.

### Full native replay and exact actual compositor

Use the previously verified Teacher C6 package's base replay and exact canonical repository checkout at `repo/`; local authorized MISC and original authentic actors. Overlay this package's `replay/teacher/scene11_work/` and `replay/teacher/misc_preflight.py` into the base. Restore earlier exact published stage members and data from DEPENDENCIES.json, placing their locally rehydrated actual copies in the indicated prior replay scene paths. This pins original S02R8 booth F0240, S07R4 Principal with attached prior coffee stain F1517, S09R2 original classroom F1682 and S10R3 pale hall F2153. Original prior S09 exact moved desk/arm solution and S08 approved authored skin-only arm palette remain pinned dependencies.

Prepare four exact saved native stage inputs locally:

    python3 scripts/restore_transport.py --group scene11 --output ../s11-portable
    mkdir -p replay/teacher/scene11_work/scene11_r3
    for n in S11_Classroom_Stage_First S11_Principal_Booth_Stage_First S11_Pale_Hall_Stage_First; do
      blender --disable-autoexec -b "../s11-portable/native/$n.blend" --python-exit-code 97 --python scripts/relink_project_misc.py -- --misc-dir "$MISC_DIR" --output "replay/teacher/scene11_work/scene11_r3/$n.blend"
    done
    cp ../s11-portable/native/S11_Stinger_Stage_First.blend replay/teacher/scene11_work/scene11_r3/S11_Stinger_Stage_First.blend

Execute current generators and compositor (run in the isolated replay root with private recovered facial assets):

    blender --disable-autoexec -b --python-exit-code 97 --python replay/teacher/scene11_work/s11_classroom_crackle_r2.py -- full scene11_r3
    blender --disable-autoexec -b --python-exit-code 97 --python replay/teacher/scene11_work/s11_principal_booth_r2.py -- full scene11_r3
    blender --disable-autoexec -b --python-exit-code 97 --python replay/teacher/scene11_work/s11_hall_phone_drop_r2.py -- full scene11_r3
    blender --disable-autoexec -b --python-exit-code 97 --python replay/teacher/scene11_work/s11_original_comic_stinger_r3.py -- full scene11_r3
    python3 replay/teacher/scene11_work/scene11_post_actual.py scene11_r3

Snap mode evaluates the whole corresponding native range and saves/renders its representative current native pose checkpoints; guard mode only evaluates all native geometry/state rows. R3 actual compositor uses approved local DejaVu Bold font (use environment variable DEJAVU_BOLD if installed elsewhere) and same original caption cues, y=217 on F2210–2284, y=146 other story frames; independent authored stinger raw uses local PIL GaussianBlur radius 1.0. No source media comparison embedded. Current compositor sets FFmpeg no-overwrite, so use an output location with no existing MP4.

### Read-only packed physical proof

Restore the exact four previously approved native stage members using checksums in DEPENDENCIES.json, rehydrating original faces only in a separate local working copy. Place the files as exact prior native dependencies:

    replay/teacher/scene02_work/scene02_r8/snapshots/S02_Booth_0240.blend
    replay/teacher/scene07_work/scene07_r4/snapshots/S07_Office_1517.blend
    replay/teacher/scene09_work/scene09_r2/snapshots/S09_Classroom_1682.blend
    replay/teacher/scene10_work/scene10_r3/snapshots/S10_Hall_2153.blend

Run all original same-revision native proof scripts after this scene's snap/full replay:

    blender --disable-autoexec -b --python-exit-code 97 --python replay/teacher/scene11_work/actual_s11_classroom_packed_support.py -- scene11_r3
    blender --disable-autoexec -b --python-exit-code 97 --python replay/teacher/scene11_work/actual_s11_booth_packed_support.py -- scene11_r3
    blender --disable-autoexec -b --python-exit-code 97 --python replay/teacher/scene11_work/actual_s11_hall_packed_support.py -- scene11_r3

These validate actual original stock six rigid parts, real seated/grounded support geometry, unchanged previous room and identity, prior physically attached coffee effects, unchanged ON AIR sign, same unique original phone/actual held-to-released-to-grounded state and skin-only genuine complexion, rather than checking a synthetic staging proxy.

### Verified portable backup and original loaded scene continuity

All 27 checksummed native members restored correctly. Strict private raw binary audit: eight Classroom members each exclude 33 distinct original face payloads and retain 41 scalar neutral authorized slots; eight Hall members each exclude 31 original/derived face payloads and retain 31 scalar neutral slots including all 24 authentic complexion states; seven Booth members each exclude two original packed face payloads (the saved stage has two neutral slots, each actual pose one active neutral slot); four independent atmospheric stinger members have no facial payload or live heads. No original face aliases, private source media/audio, external linked libraries or hidden internal path fragments.

All 23 direct checksum-restored native sample pictures rendered from local authorized rehydration and all 23 independently regenerated source sample pictures match the actual approved native decoded RGB exactly. Complete 205 native source physical/state rows validated: 56 classroom, 75 booth, 61 hall, 13 original independently authored procedural Cycles stinger. Seven actual loaded classroom snapshots retain same 269 fixed set meshes, 43 original desk-child shapes/relative poses, 72 strict original stock role parts, same twelve real dense seated supports and same four physically grounded desk legs. Six actual loaded booth snapshots retain same 72 prior fixed stage meshes and twelve new physically supported chair meshes including six real grounded foundations. Original immutable Principal six rigid parts, same prior lower pose/global scale and source coffee stains stay attached; real hip and each stationary sole checked with 1681 true rays, no foot drift, same red ON AIR sign. Seven actual loaded Hall snapshots keep same prior 70 stage meshes and nine unique existing graded grounded papers; original phone and its real original children held through F2313, independent actual release F2314 through F2323, true landed phone from F2324 onward. Final actual original phone chassis contact footprint 3531 physical ground rays (minimum gap 0.00199997 m), no landed drift. Both original soles independently checked against actual floor with 1681 rays each and zero stationary world drift. All 24 authentic authorized official alpha/complexion states independently regenerated locally: maximum RGBA delta 1.1920928955078125e-07, preserved opaque original ink RGB delta zero. All 13 original stinger state rows use 18 true independently authored procedural clouds, 13 varying temporal shapes, actual six-sample Cycles and fixed seed; no external raster or actors. Actual 205 current R3 composited frames regenerated and exact decoded RGB hashes verified, encoded byte-for-byte to current approved silent MP4 SHA and fully decoded. See VERIFY_REPORT.json and APPROVED_R3_ACTUAL_RECEIPTS.json.

    python3 scripts/verify_native_state.py replay/teacher/scene11_work/scene11_r3
    python3 scripts/verify_actual_frames.py replay/teacher/scene11_work/scene11_r3/native
    python3 scripts/verify_actual_frames.py replay/teacher/scene11_work/scene11_r3/composite --kind composite

Use --samples for stored-pose or snap-mode raw checks. Verification here confirms full205 native physical/state source replay and representative visual re-render identity, plus exact actual-only full accepted MP4 composition, rather than a second complete visual re-render or full episode/audio/owner handoff.
