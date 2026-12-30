# Slipper: portable S01–03 Blender handoff

**Approved scope:** three silent picture scenes, native f00000–f00809 (810 frames), Blender Workbench 432×768 at 60 fps. This is not an audio review or a final episode. No reference video, screenshots, sound, or paired review media are present.

| Scene | Frames | Production entry points inside this folder |
|---|---:|---|
| S01 | 0–271 | Corrected opening support / grounded motion, then SL02-C, SL03-A, SL04-C |
| S02 | 272–462 | SL05-I, SL06-D, SL07-E, SL08-H and three genuine Blender passes for the spa depth composite |
| S03 | 463–809 | SL09-H final-check, SL10-F, S03-E continuous scene build |

The silent approved actual MP4s are already under **production-assets/renders/slipper/** in the handoff branch, with exact original checksums and dimensions in locked/S01.json, locked/S02.json and locked/S03.json. This package does not duplicate those MP4s.

## Reopen and render

1. Obtain the authorized 18032010thanh-stack/jaxstory checkout and check out **80a4d152e7f34c38513b5b0d8279552b41dc468f** locally. Keep its tracked assets/cast/, lab/, scripts/, and handoff/face/ unchanged. This is a dependency checkout only; do not overwrite your active work branch.
2. Use Blender **4.3.2**, Python 3.10+ (NumPy and Pillow for the spa composite), Git, and FFmpeg to encode MP4. The handoff script has no network calls and keeps Blender auto-execution disabled.
3. Run from this folder. Choose an output outside the checked-out export:

       python render_scene.py --repo /path/to/pinned-jaxstory --out ../slipper-smoke --smoke
       python render_scene.py --repo /path/to/pinned-jaxstory --out ../slipper-build --scene S02
       python render_scene.py --repo /path/to/pinned-jaxstory --out ../slipper-keys --scene S03 --frames 637 647 652 794 809
       python render_scene.py --repo /path/to/pinned-jaxstory --out ../slipper-local --hydrate-only render/cast-pack-E/Slipper_Cast_Authoring.blend
       python render_scene.py --repo /path/to/pinned-jaxstory --out ../slipper-local --hydrate-only pose_snapshots/S02_F445.blend

The numbered Cast E parts are **one** Blender file, not separate characters. The wrapper verifies both parts, reconstructs the cast file byte-for-byte, and restores original face/hair textures in a disposable local copy. For interactive work, use --hydrate-only to make a local Blender file; don't commit the locally restored exports. The split pose snapshot parts are likewise handled automatically. The original cast has 13 story actor IDs and the same approved Son/Mom variants. The **timeline is procedural**. The three files in pose_snapshots/ are **sampled native editable poses** at f92, f445 and f647, not fully keyed timelines. For the spa, the raw Blender surface in the snapshot is just one stage of the final frame; use the replay code for the exact three-pass composite. The replay scripts regenerate native frame renders, not by pressing Play on the single-pose files.

Legacy helpers are included only where a current scene executes them. Their historical names do not mark an earlier production take as approved. Small runtime locks bind predecessor poses to exact portable code; approved_production_script_sha256 identifies the original version before relative path adaptations. Cast E original hash is preserved separately from the handoff copy. See [licenses and credits](LICENSES_AND_CREDITS.md).
