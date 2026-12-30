# Editable production sources

These sources are the current recoverable versions, not completed episodes.

| Group | Contents | Reopen verification |
|---|---|---|
| [Slipper S01–S03](slipper/README.md) | Cast E, 3 editable pose snapshots, full procedural 810-frame replay source, licensed props and continuity checkpoints | 10/11 sampled actual RGB exact, one differs by 9 pixels (max 3/255). |
| [Slipper S04 O](slipper-s04-o/README.md) | 473-frame replay source, 2 editable native pose snapshots, original cast dependency pinned, new licensed props and exact outgoing continuity. | 6/6 procedural and 2/2 reopened pose RGB exact. |
| [Teacher C6 / S01 R3](teacher/README.md) | Original C6 cast, 2 editable scene 1 snapshots and replay code. R3 is the previous baseline reopened by owner. | 2 rehydrated samples exact; source rebuilt all 8 selected poses. |
| [Teacher S01 R4](teacher-r4/README.md) | 8 editable packed poses; updated flame, external cord, physical light, same-native guidance and grading replay. R4 supersedes R3. | 3 restored raw renders, 2 outdoor native guides and final grades exact. |
| [Teacher S02 R8](teacher-scene02/README.md) | 6 editable packed native poses, complete 160-frame procedural replay and captions. | All 6 rehydrated samples exact, procedural source rebuilt 6 poses. |
| [Slipper S04 Q](slipper-s04-q/README.md) | Delta-only opening acting/camera correction, two editable poses; exact S01–03 and O dependencies pinned. | 9/9 procedural RGB and both restored pose RGB exact. |
| [Slipper S05 I](slipper-s05-i/README.md) | Current 320-frame scene source and gait, authored school textures, licensed caption recipe, 2 editable poses, exact dependencies and outgoing lock. | 13/13 raw and captioned source samples, 2 direct pose RGB exact. |
| [Teacher S03 R9](teacher-scene03-r9/README.md) | Four corrected bathroom poses plus replay and five exact old classroom dependencies. | All9 native RGB exact, all178 composited PNG/decoded video RGB exact. |
| [Teacher S03 R7](teacher-scene03/README.md) | 9 editable pose snapshots, 178-frame bathroom/PA/classroom procedural sequence and physical chair correction. | 9/9 fresh restored RGB exact; all poses rebuilt and complete generated MP4 reproduced byte-identically. |
| [Teacher S04 R4](teacher-scene04/README.md) | 12 editable native poses, 203-frame source replay, shared stair and school geometry, actual paper/phone. | All 12 raw and 4 native guide/grade RGB exact; full generated silent MP4 reproduced byte-identically. S3 correction seam recheck pending. |
| [Verified original-stock motion presets](verified-motion-presets/README.md) | 7 role-specific motion seeds, 90 pose rows, exact original stock rotations and phase/support evidence. | Fresh portable extraction byte-identical; re-ground and verify on target scene. |
| [Teacher S05 R5](teacher-scene05/README.md) | 12 editable poses, exact paper-trajectory source, pinned prior stair geometry, complete 322-frame replay. | All12 raw RGB exact, actual source rebuild and 9 final support hulls verified, full MP4 byte-exact. |
| [Teacher S06 R6](teacher-scene06/README.md) | Six editable poses and initial saved preflight; complete 140-frame scene replay with exact classroom dependency. | 6 restored and 6 freshly regenerated raw poses RGB exact, all140 guard0, actual MP4 byte-exact. |
| [Teacher S07 R4](teacher-scene07/README.md) | 15 editable poses plus 2 saved initial stage sources, full 275-frame physical scene replay, mug/coffee VFX and prior stair/paper dependency. | All15 restored and 15 source-replayed RGB exact; full275 geometry and recreated MP4 exact. |
| [Teacher S08 R2](teacher-scene08/README.md) | 13 editable poses + saved stage, complete 164 source replay, skin-only palette recipe from authorized canonical alpha and unchanged facial ink. | All13 restored and 13 source-regenerated RGB exact; entire MP4 byte-exact, all original+derived facial raster payloads excluded. |
| [Pick Dad S04 H2](pick-dad-scene04/README.md) | Two animated native components covering the 416-frame whole scene, original stock gait correction, CC0 teddy and authored photo recipe. | 17/17 native RGB and 7 photo-border samples exact, actual full H2 MP4 reconstructed byte-identically. |
| [Pick Dad S05 H4b](pick-dad-scene05/README.md) | One exact full307 native editable timeline, licensed 3310 contour, actual native prop/actor/camera and recipe. | All14 restored RGB exact; all307 pose signatures and 170 sweep checks exact; complete actual MP4 re-encoded byte-identically. |
| [Pick Dad S06 Court F / Field G](pick-dad-scene06/README.md) | Two complete original-rig keyed timelines, 419 stored native states covering actual 303-frame scene, same SON fantasy wardrobe and CC0 ball. | All26 fresh actual RGB exact, full419 stored states and animation keys exact, full303 generated MP4 byte-exact. |
| [Pick Dad E4+Son / S01–S03](pick-dad/README.md) | Original actors and layered authored wardrobe, 10 animated native Blender components covering all 764 frames, compositor and exact source manifest. | 10 rehydrated native samples exact; all 3 complete generated silent MP4s rebuilt byte-identically. |

Use the exact versioned canonical donor checkout and authorized MISC assets described in each README. Public .blend files contain neutral placeholder materials for the original MISC image slots (Slipper also restores original hair rasters locally); they do not duplicate the original unverified image pixels. Transport parts are SHA-256 checked during reassembly. A Blender snapshot is an editable pose, not a keyed timeline; use the procedural replay for entire Teacher and Slipper scenes. Dad native components retain keyed local timelines. Public previews are silent; do not claim audio or complete episode final.

The root [production workflow](../../production-docs/SYNC.md) records scene-gate updates and periodic GitHub synchronization. New sources receive new versions rather than overwriting accepted checkpoints.

Slipper S04 Q source handoff references the exact authoritative native render; it is restored from `../renders/slipper/scene04-Q-silent.mp4.parts/MANIFEST.json` and `restore.py`, not the smaller playable review proxy.
