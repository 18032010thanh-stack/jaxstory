# Slipper scene 04 O: incremental native source handoff

Scene S04, approved independently at picture-only scene gate, native frames **810–1282 (473 frames)** at 432×768 and 60 fps. The complete actual native silent MP4 is stored separately under the branch's production-assets/renders/slipper/; exact approved SHA and delivery scope are in payload/locked/SCENE04_APPROVAL.json. No paired reference, private source clip, audio, or rejected take is included.

## Use the exact prior portable handoff

This folder extends the published Slipper S01–03 source. The prior version is pinned by SHA-256 in BASE_REQUIREMENT.json. Do not overwrite it or rebuild cast geometry. The root Slipper S01–03 source must be downloaded too, including its MANIFEST.json and the four numbered parts of Cast E. The S04 helper validates every prior file against the pinned manifest and every new payload file against PAYLOAD_MANIFEST.json, joins them temporarily, then uses the same canonical local texture restoration code. It never modifies the base checkout or the portable files.

Use Blender 4.3.2, Python 3.10+, NumPy, Pillow, Git, FFmpeg. As in the S01–03 handoff, a separate canonical jaxstory checkout at 80a4d152e7f34c38513b5b0d8279552b41dc468f supplies the original MISC texture channels and source rigs. Keep autoexec disabled.

    python render_s04.py --base /path/to/slipper-s01-03 --repo /path/to/pinned-jaxstory --out ../s04-smoke --smoke
    python render_s04.py --base /path/to/slipper-s01-03 --repo /path/to/pinned-jaxstory --out ../s04-build
    python render_s04.py --base /path/to/slipper-s01-03 --repo /path/to/pinned-jaxstory --out ../s04-local --hydrate-only S04_F1100
    python render_s04.py --base /path/to/slipper-s01-03 --repo /path/to/pinned-jaxstory --out ../s04-local --hydrate-only S04_F1265

The scene's complete motion code is procedural (scene04_school.py), not a keyed 473-frame Blender timeline. The native editable pose snapshots at F1100 and F1265 are split into individually verified parts under payload/pose_snapshots/; the helper automatically joins the parts and restores authorized original face/hair texture pixels locally. Do not publish the locally hydrated copies as a new redistributable source package.

The new independent scene gate and outgoing continuity are recorded, as are the previous S03 code dependency and exact physical support measurements. See actual approved scope rather than mistaking the incremental handoff for an audio/final episode or a new owner review. For new runtime asset credits, see LICENSES_AND_CREDITS.md.
