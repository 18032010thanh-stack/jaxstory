# Storytime ordinary production assets

Current renders are actual generated Blender picture previews of complete narrative scenes, intentionally silent, not the original reference videos. Master 1080×1920/30 with final sound is not yet complete.

- [Source files and restoration instructions](source/README.md)
- [Generated scene renders](renders/)
- [Character look library](../approved-cast-20261230/README.md)
- [Production knowledge and QA status](../production-docs/README.md)

## Render previews
- Teacher: Scene 1 R3 is a preserved superseded baseline. Scene 1 R4 independently passed whole-scene animated 3D fire, visible exterior cord, natural local light and body-clearance QA; S2 R8, S3 R9, S4 R4, S5 R5, S6 R6, S7 R4, S8 R2 and S9 R2 independently passed, including both S3 corrected seams and later joints. S3 R7 superseded bathroom baseline.
- Slipper: scenes 1–6 independently passed, current S4 Q and S5 I include owner-directed acting and chase corrections. S4 O retained as superseded baseline. S6 G current.
- Pick Dad: scenes 1–6, E4 + Son wardrobe refinement and exact native grounded gait, independently passed whole-scene picture QA. S5 H4b and S6 Court F/Field G current.

All public source packages retain the exact canonical role/rig dependencies, authored assets and reproducible recipes; original MISC texture bytes and other raw private source material are not duplicated. Restore locally using authorized canonical dependencies. See [sync workflow](../production-docs/SYNC.md). No Google Drive synchronization.

Slipper S04 Q exact native master (21.96 MB) is preserved as ordered SHA-verified transport parts at `renders/slipper/scene04-Q-silent.mp4.parts/`; run `restore.py` to reconstruct the exact named file. The separate `scene04-Q-review-proxy-silent.mp4` is a smaller playable H.264 review derivative of the same 473-frame silent scene, not a byte-identical master.

Slipper S05 I exact native master similarly reconstructs from `renders/slipper/scene05-I-silent.mp4.parts/`; separate playable `scene05-I-review-proxy-silent.mp4` preserves scene length/frame count but is not byte-identical.

Slipper S06 G exact native master reconstructs from `renders/slipper/scene06-G-silent.mp4.parts/`; separate `scene06-G-review-proxy-silent.mp4` is a playable smaller derivative, not the byte-identical master.
