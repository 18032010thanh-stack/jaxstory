# Teacher S03 R7 native handoff
The current R7 complete narrative scene passed independent visual review and its S02→S03 seam. F400–577 inclusive at native 60 fps, 178 actual frames (2.9667 s). The published actual-only silent preview is production-assets/renders/teacher/scene03-R7-silent.mp4, SHA-256 67444d4dc012bc6180a08bbc7e5768fbdc3801835958a6fdae94262b9ba0af97. This is not a whole episode, audio approval, or 1080 × 1920 / 30 fps final.

Nine editable stored native pose snapshots:
- Bathroom F400, 437, 462, 511 (112 source-native visual frames).
- Classroom speaker/reaction F512, 544, 549, 552, 577 (66 source-native visual frames).

These snapshot files preserve the actual original scene geometry, camera, stock R6 pivots/identity, and pose but are not full animation timelines. The included source rebuilds the complete scene. All original MISC facial raster pixels are absent; approved head/material and expression ID mapping remain, with neutral packed placeholders for local authorized canonical reconstruction. The existing canonical donor rig and project accessory shapes remain unchanged; no new independent rights claim is made. No external reference pictures, original video/audio or side-by-side comparison boards are included.

## Restore the snapshots
Use Python 3, Zstandard CLI, Blender 4.3.2, Pillow, FFmpeg and local licensed DejaVu Sans Bold. From the package directory:

    python3 scripts/restore_transport.py --group scene03 --output .
    blender --disable-autoexec -b native/S03_Classroom_0552.blend --python-exit-code 97 --python scripts/render_stored_pose.py -- --misc-dir "$MISC_DIR" --output local-preview/F552.png

MISC_DIR is the user's authorized extracted canonical textures/Misc directory from existing project pin 80a4d152e7f34c38513b5b0d8279552b41dc468f. Each original expression source SHA is checked on local relinking; preserve generated expression copies locally.

## Rebuild all 178 frames
Use the adjacent Teacher base C6 replay (R3 handoff), its pinned repository and rehydrated C6 cast, plus the current Teacher R4 pose archive. These two preceding handoffs supply the source code, original body rig, and authored existing classroom. Copy this package's replay/teacher/scene03_work/ to the base replay layout. Restore F108 from the Teacher R4 native snapshot group; its original production file was exactly the R3 classroom F108, untouched by the R4 exterior changes. Rehydrate that F108 pose locally into the original base relative path, so S03 uses the same physical classroom rather than inventing another one. Run from the prepared base Teacher replay package:

    blender --disable-autoexec -b /path/to/restored/Teacher-R4/native/S01_Interior_0108.blend --python-exit-code 97 --python scripts/relink_project_misc.py -- --misc-dir "$MISC_DIR" --output replay/teacher/scene01_work/scene01_r3/snapshots/S01_Interior_0108.blend
    blender --disable-autoexec -b --python-exit-code 97 --python replay/teacher/scene03_work/bathroom_scene_final_s3.py -- guard scene03_r7
    blender --disable-autoexec -b --python-exit-code 97 --python replay/teacher/scene03_work/classroom_speaker_scene_final_s3.py -- guard scene03_r7
    blender --disable-autoexec -b --python-exit-code 97 --python replay/teacher/scene03_work/bathroom_scene_final_s3.py -- full scene03_r7
    blender --disable-autoexec -b --python-exit-code 97 --python replay/teacher/scene03_work/classroom_speaker_scene_final_s3.py -- full scene03_r7
    python3 replay/teacher/scene03_work/scene03_post_actual.py scene03_r7

The new classroom models true side windows, wall-mounted PA speaker and previously unseen school pupils in the same coherent room. Three connected new chair pads/legs are raised using measured physical residuals; original body/pose and camera remain untouched. The exact prior-gap measurements are constants in the public replay, not an input dependency on unapproved older scene drafts. The actual singing story cue consists of authored silent 3D note shapes and motion timing, not source sound. Full QA verified distinct bathroom physical interactions and 66 classroom native collision/camera checks. Caption Y rises from 146 to 205 only from F551 so the physical audience stays readable. No claim that a separate full episode or its audio is ready.

## Verified package
All nine native pose files checksum-restored; all original packed face payloads were verified absent and all used head-image slots neutral prior to local authorized relinking. All nine fresh native pose renders were RGB-identical to actual R7 originals. The public replay was independently smoke-tested with the restored exact prior F108 classroom, rebuilding all four bathroom and five classroom poses. The actual-only compositor recreated the published 178-frame silent preview byte-for-byte from the production native images. No new full scene rerender or audio approval is asserted.
