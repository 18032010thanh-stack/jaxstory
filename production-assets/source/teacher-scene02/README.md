# Teacher S02 R8 editable handoff
S02 visually passed independent complete-scene review: 160 original timeline frames F240–399 (2.667 s at 60 fps), coherent announcement booth, console switch off at F343, wearable red still on and visible at F364. Same approved Davis C6. No audio, no full-episode final. Actual silent video: `production-assets/renders/teacher/scene02-R8-silent.mp4`, SHA-256 c1c54f6a52dc9c32bfeea9541a192b04c994593d6a83131030be7b021bf4d632.

The six packed editable files are native stored pose snapshots (F240/284/328/343/364/399), not animated timelines. They retain original approved rig, pose, costume, camera, authored booth/console geometry, material assignments and physical setup. The full scene is regenerated using the authored script below. Only source-linked MISC slot identifiers and neutral skin color are carried; the original face texture pixels are not redistributed. The canonical donor is the already-published own-project pin, not a new external asset nor a blanket independent license claim.

## Restore snapshots and view a local exact pose
```sh
python3 scripts/restore_transport.py --group scene02 --output .
blender --disable-autoexec -b native/S02_Booth_0343.blend --python scripts/render_stored_pose.py -- --misc-dir "$MISC_DIR" --output local-preview/F343.png
```
Use the authorized same canonical `MISC_DIR` as in the adjacent Teacher handoff. The relink script verifies the SHA of every required canonical expression. Keep generated rehydrated copies local.

## Rebuild the scene
1. Prepare the Teacher C6 replay tree and authorized pinned dependencies (same adjacent Teacher handoff). Apply the included `replay/teacher/scene02_work/` directory onto the base replay tree without changing its pinned C6 cast. The optional prior S01 baseline file is only checked for integrity if present.
2. Run native solid checks, then render and apply the scripted caption pass. From the base Teacher package:

```sh
blender --disable-autoexec -b --python-exit-code 97 --python replay/teacher/scene02_work/booth_scene_r8.py -- guard scene02_r8
blender --disable-autoexec -b --python-exit-code 97 --python replay/teacher/scene02_work/booth_scene_r8.py -- full scene02_r8
python3 replay/teacher/scene02_work/scene02_post_actual.py scene02_r8
```

DejaVu Sans Bold is required for caption QA; set `STORYTIME_DEJAVU_BOLD` if installed under a different path. This public export has only generated geometry, fully authored booth texture materials, actual-only post code and replay tools; no reference media or back-to-back source QA boards are included.
