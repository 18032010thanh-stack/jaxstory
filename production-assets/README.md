# Storytime ordinary production assets

Current renders are actual generated Blender picture previews of complete narrative scenes, intentionally silent, not the original reference videos. Master 1080×1920/30 with final sound is not yet complete.

- [Source files and restoration instructions](source/README.md)
- [Generated scene renders](renders/)
- [Character look library](../approved-cast-20261230/README.md)
- [Production knowledge and QA status](../production-docs/README.md)

## Render previews
- Teacher: Scene 1 R3 is a preserved superseded baseline. Scene 1 R4 independently passed whole-scene animated 3D fire, visible exterior cord, natural local light and body-clearance QA; S2 R8, S3 R9, S4 R4 and S5 R5 independently passed, including both S3 corrected seams and S4→S5. S3 R7 superseded bathroom baseline.
- Slipper: scenes 1–4 independently passed, current S4 Q includes owner-directed acting correction. S4 O retained as superseded baseline.
- Pick Dad: scenes 1–4, latest E4 + Son wardrobe/hair refinement and corrected actual native stock gait, independently passed whole-scene picture QA.

All public source packages retain the exact canonical role/rig dependencies, authored assets and reproducible recipes; original MISC texture bytes and other raw private source material are not duplicated. Restore locally using authorized canonical dependencies. See [sync workflow](../production-docs/SYNC.md). No Google Drive synchronization.

Slipper S04 Q exact native master (21.96 MB) is preserved as ordered SHA-verified transport parts at `renders/slipper/scene04-Q-silent.mp4.parts/`; run `restore.py` to reconstruct the exact named file. The separate `scene04-Q-review-proxy-silent.mp4` is a smaller playable H.264 review derivative of the same 473-frame silent scene, not a byte-identical master.
