# Teacher S01 R4 current approved visual scene
R4 independently passed the entire narrative scene F000–239 (240 frames / 4.000 seconds at 60 fps) and the continuous visual seam into S02 R8. It supersedes the R3 outdoor baseline only: original accepted R3 classroom 109 frames retained; new 131 outdoor physical frames. The generated-only silent preview is production-assets/renders/teacher/scene01-R4-silent.mp4, SHA-256 5946edf64e80cb6f0abf4626569c8c94fc4b58cee0c3ce8c340402f99d514f55. No audio, full episode, or V2 approval is implied.

Eight native edit-ready stored pose snapshots F0,38,62,108,109,152,179,239 are included. These snapshots are not animation timelines and must not be passed to Blender's animation render as though animated. Current full 240-frame scene regeneration uses the authored scripts. No original third-party face raster, user reference video/picture/audio or source comparison board is included. Exact original C6 donor roles and scene materials remain. Canonical original donor accessory provenance as documented in the user's existing pinned project, not a new third-party license claim. Some original material slots require face reconstruction using authorized local MISC texture files with pinned per-file SHA.

## Restore native snapshots

From this package directory:
    
    python3 scripts/restore_transport.py --group scene01-r4 --output .
    blender --disable-autoexec -b native/S01_Yard_0152.blend --python-exit-code 97 --python scripts/render_r4_pose.py -- --misc-dir "$MISC_DIR" --output local-preview

For outdoor poses the helper renders the current physical Cycles frame and a same-geometry Workbench detail guide (not source imagery). For the full scene, the included denoise/grade script blends only native physical/guide renders. Dependencies: Blender 4.3.2, Python 3, Zstandard, NumPy, SciPy, Pillow, FFmpeg and licensed local DejaVu Sans Bold. MISC_DIR is the original authorized canonical textures/Misc directory referenced by the previous Teacher C6 source handoff. Do not commit local face-rehydrated files.

## Build all 240 frames from the current production scripts

Start with the original Teacher base C6 replay from the adjacent R3 handoff. Prepare its authorized pinned repository and rehydrated C6 cast as documented. Overlay the current folder replay/teacher/scene01_work/ into that base (same geometry and materials dependencies). Then run the existing unchanged classroom full recipe and its caption/puff pass before generating or compositing the new yard:

    blender --disable-autoexec -b --python-exit-code 97 --python replay/teacher/scene01_work/interior_scene_support_r3_final.py -- full scene01_r4
    python3 replay/teacher/scene01_work/scene_composite.py scene01_r4
    blender --disable-autoexec -b --python-exit-code 97 --python replay/teacher/scene01_work/yard_scene_r4_final.py -- guard scene01_r4
    blender --disable-autoexec -b --python-exit-code 97 --python replay/teacher/scene01_work/yard_scene_r4_final.py -- full scene01_r4
    python3 replay/teacher/scene01_work/r4_composite_actual.py scene01_r4
    ffmpeg -n -framerate 60 -start_number 0 -i replay/teacher/scene01_work/scene01_r4/composite/render_%04d.png -frames:v 240 -c:v libx264 -crf 17 -pix_fmt yuv420p -an Teacher_S01_R4_local.mp4

R4 physical fire uses genuine animated authored flame geometry, emission/alpha, bloom and actual scene light response, not a sequence of manually copied reference patches. Rounded woven rope has genuine surface/fiber appearance and maintained external body clearance. The teacher and crowd keep original actor IDs, camera framing and expressive timing; highlight clipping is prevented. The actual-only generated guide and raw physical scene are both retained by the regeneration workflow, but no redundant frame archives are distributed.

## Verified package
All eight editable snapshots were strictly audited for absence of every original packed facial raster payload and for neutral used head-image slots. The full transport was checksum-restored. After authorized local expression reconstruction, freshly rendered classroom F38 and physically lit exterior F152/F239 were exact RGB matches to the original production outputs; both same-native guides and both graded outputs were also exact. The public replay script rebuilt the four outdoor spot-check poses in a fresh dependency layout. These checks establish a reproducible native backup, not a new 240-frame full rerender or audio approval.
