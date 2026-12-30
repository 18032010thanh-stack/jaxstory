# Slipper S04-Q: owner-directed opening correction

This incremental source handoff applies the independently reviewed Q picture correction to the exact already-published Slipper S01–03 and S04-O portable sources. Complete scene remains native F810–1282 inclusive, 473 frames, 432×768, 60 fps, silent. Current approved actual MP4 is separately published at production-assets/renders/slipper/scene04-Q-silent.mp4; actual SHA and scope are recorded in payload/locked/SCENE04_Q_APPROVAL.json.

- F810–879: first 70 opening frames retain the improved deliberate laugh, asymmetric stock shoulder arcs and lower camera.
- F880–948: corrected second angle, 69 frames, with the final 12% wider optical lens and same original acting arc and physical positions.
- F949–1282: 334 unchanged native decoded tail frames from O. The historical O source lock and exact outgoing pose state remain pinned for the next scene. This package does not republish that stable source, cast, old snapshots, props, or any video.

The full authored Q source is reconstructed exactly from seven verified line edits in SCENE04_Q_PATCH.json; both the approved original code and portable code checksums are recorded. The restored procedural renderer regenerates native picture frames; its default MP4 encoding is not promised to reproduce the exact separately approved decoded patch assembly or remux bytes.

## Use

Download the exact prior S01–03 source package and S04-O incremental source package. BASE_REQUIREMENTS.json pins both manifests. Use Blender 4.3.2, Python 3.10+, NumPy, Pillow, Git, FFmpeg and the authorized canonical source checkout at revision 80a4d152e7f34c38513b5b0d8279552b41dc468f. Keep autoexec disabled. The helper verifies both dependencies, all payload hashes, reapplies the Q patch, and uses the existing approved texture hydration in a disposable local directory; it never modifies either prior source.

    python render_s04_q.py --base /path/to/slipper-s01-03 --o /path/to/slipper-s04-o --repo /path/to/pinned-jaxstory --out ../s04-q-smoke --smoke
    python render_s04_q.py --base /path/to/slipper-s01-03 --o /path/to/slipper-s04-o --repo /path/to/pinned-jaxstory --out ../s04-q-build
    python render_s04_q.py --base /path/to/slipper-s01-03 --o /path/to/slipper-s04-o --repo /path/to/pinned-jaxstory --out ../s04-q-local --hydrate-only S04_Q_F850
    python render_s04_q.py --base /path/to/slipper-s01-03 --o /path/to/slipper-s04-o --repo /path/to/pinned-jaxstory --out ../s04-q-local --hydrate-only S04_Q_F914

The two new native editable Blender files are **individual pose snapshots**, not full keyed timelines. Their split pieces reassemble only after checksum verification, and canonical original face/hair textures are restored locally from the pinned existing project inputs. These original rasters are not duplicated in the distributed snapshots. Do not publish the hydrated local copies. No new downloaded prop, source image, reference video, private audio or old draft is included. All external asset credits remain as identified in the earlier O and S01–03 source packages. See APPROVED_PHYSICAL_PROOF.json and SMOKE_TEST.json for measured picture gates and clean replay evidence; no audio, final episode, or V2 approval is claimed.
