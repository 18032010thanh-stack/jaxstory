# Pick Dad S04 H2 native scene handoff
**Independent complete-scene picture PASS**, 416 original frames F764–1179, 540 × 960 / 60 fps after the authored photograph post step. This is not an owner-approved episode, audio pass, or final export. Published actual-only silent preview: production-assets/renders/pick-dad/scene04-H2-silent.mp4, SHA-256 64805ae19adee04d37f43491445fdc4028e729ce50e94cdd12fec6129220e5ed.

Two full Blender timelines are authoritative production H2 sources, rather than pose snapshots or rejected test code. Court has 416 local animation frames (277 visible); forest has 139 native photograph frames. Exact original six-part R6 rest geometry and identities from the existing canonical project pin are retained. Some original canonical donor accessory shapes carry game-platform provenance; no new independent rights or off-project redistribution grant is claimed. No user source frames, audio or private analysis boards/video are included. MISC slots retain only neutral skin color and numbered SHA-pinned local relinking metadata.

| Native component | Source frame interval | Local start |
|---|---|---:|
| Court H2 | 764–905 | 1 |
| Forest photo | 906–979 | 1 |
| Court H2 | 980–1054 | 217 |
| Forest photo | 1055–1119 | 75 |
| Court H2 | 1120–1179 | 357 |

## Restore and render
Use Python 3, Zstandard CLI, Blender 4.3.2, Pillow, FFmpeg and local licensed Poppins Bold/DejaVu Sans Bold Oblique fonts. The complete transport archives concatenate the listed ordered ≤4 MiB parts then validate every member hash. Change into this package directory; run:

    python3 scripts/restore_transport.py --group scene04 --output .
    blender --disable-autoexec -b native/S04_COURT_H2.blend --python-exit-code 97 --python scripts/render_s04.py -- court --misc-dir "$MISC_DIR" --output native-frames
    blender --disable-autoexec -b native/S04_FOREST.blend --python-exit-code 97 --python scripts/render_s04.py -- forest --misc-dir "$MISC_DIR" --output forest-raw
    python3 scripts/pack_photo.py --raw forest-raw --output native-frames --font "$DEJAVU_BOLD_OBLIQUE"
    python3 scripts/compose_scene.py S04 --raw-frames native-frames --font "$POPPINS_BOLD" --mp4 scene04-local.mp4

MISC_DIR is the user-authorized project's original extracted textures/Misc folder from canonical pin 80a4d152e7f34c38513b5b0d8279552b41dc468f. Exact local restoration refuses any canonical PNG whose SHA differs. Keep restored raster copies local; the GPL exporter does not establish texture rights.

## Reusable authoring and motion lessons
- Old G source declared quaternion poses but actual stock legs remained Euler, causing airborne support in 26 native walking states. H activated quaternion mode; H2 fixed crossing feet with a planted right pivot and pure sagittal native gait. All 40 affected actual rail samples max 1.066e-6; all 277 loaded courtroom support checks pass; 239 visible states unchanged and 38 actually rerendered. Prior G/U drafts excluded.
- Forest is independently authored, not a video still. Actual rigid bear and existing AP03 avatar are supported. The photograph crop/border is recreated by code. 264 torso-support rays minimum .002108; actor floor contact .002.
- Small prop: [Mint Low Poly Teddy Bear](https://mint.gg/free-3d-models/low-poly-teddy-bear), CC0 1.0; source SHA in recipes/props/teddy_bear/source_manifest.json. CC0 GLB and diffuse map included for procedural tan cloth (run authored_material.py locally before standalone Blender prop-authoring recipe). The authored textile is already packed in the forest scene.
- Original AP04 approved rig unchanged. Own gray-green, white, silver armor fabric and cosmetic-only white hair palette helper under recipes/. Add previous Pick Dad handoff's recipes/ directory to the import path for reusable authoring. Native scenes already apply the updates; do not apply twice.
- Vinish.dev CC BY 4.0 gavel and clock remain credited and adapted; see previous Pick Dad source register. Font/project license notices included.

## Verified native backup
Both full timelines SHA-restored from the complete transport. All original packed face raster payloads were checked absent from the complete decompressed editable files, and all remaining used head-image slots are neutral. Ten court and seven forest restored samples were freshly rendered from their actual native timelines after local authorized MISC restoration, with maximum raw RGB difference 0. All seven forest photograph border reproductions also match exactly. The complete actual-only caption/encode reconstruction from the existing 416 native generated frames is byte-identical to the published silent preview.
