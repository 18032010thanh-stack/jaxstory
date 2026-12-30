# Pick Dad S07 R2 — current accepted native source

Independent complete S07 R2 visual PASS and exact S06→S07 joint PASS. Global F1790–2267, 478 visible native frames at 60 fps (7.9667 s), 540×960. This current scene is picture-only, not full episode audio or owner final format approval. Actual generated preview SHA-256 `de9145b13bb0f7f15f086533a619b0d498c241e3f6e4200b3ad2149f967ee0fa`, identified by the actual-only render path in TRANSPORT.json.

Four fully keyed editable native timelines, not representative poses or an image plate: Court F local 1–387 (global 1790–2176, visible 1790–2016 and 2068–2176, continuous physical offscreen state in classroom cut); Classroom R2 local 1–51 (2017–2067), Payoff D local 1–79 (2177–2255), and authored original Flash R2 local 1–12 (2256–2267). This release preserves all 529 native keyed timeline states (478 visible plus 51 offscreen Court states), original R6 joints and identities, current original geometry/hair/outfits, separate real props, camera and materials.

The bounded classroom correction uses the same genuine MISC47→8 teacher, exact original R6 stock shoulder motion, one dimensional A+ worksheet travelling from image-left 0.14552 to 0.40200 across the picture through F2042, real book contact at F2044, stock shoulder withdrawal/up at F2047–53. Original neutral authored light/haze component has a bright warm cream glint and visibly rising connected cloud and lateral haze. It uses no real incident footage, source image, weapon or audio. S07 uses actual dimensional CC0 Mint Modeler Red Lipstick (original material and mesh except separated cap, authored gold color correction), previously credited same-project props, new independently authored AP06 clothing atlases and report-card art. See recipes/props/lipstick and prior pinned project credits and licenses. The pin does not imply a blanket redistribution license for the original MISC texture pack or user references.

## Restore and edit

Requires Python 3, the Zstandard CLI, Blender 4.3.2, the user's authorized local MISC textures from the canonical repo commit named in native_scene_manifest.json, and Poppins Bold for the captioned preview. Restore the four raw editable Blender files by exact length/SHA verification:

    python3 scripts/restore_transport.py --group scene07 --output .

Original numbered MISC face raster payloads and their original composites are not included. Each exact neutral face slot is marked with its canonical MISC index, source digest and matte. Keep rehydrated copies local. (MISC_DIR points to the authorized extracted textures/Misc directory, not a public source archive.) No face or hair raster payloads from the protected original set, raw user reference images/video/audio, private paired review images or external linked files are included.

    blender --disable-autoexec -b native/S07_COURT_F.blend --python-exit-code 97 --python scripts/relink_project_misc.py -- --misc-dir "$MISC_DIR" --output local-work/S07_COURT_F.blend
    blender --disable-autoexec -b native/S07_CLASSROOM_R2.blend --python-exit-code 97 --python scripts/relink_project_misc.py -- --misc-dir "$MISC_DIR" --output local-work/S07_CLASSROOM_R2.blend
    blender --disable-autoexec -b native/S07_PAYOFF_D.blend --python-exit-code 97 --python scripts/relink_project_misc.py -- --misc-dir "$MISC_DIR" --output local-work/S07_PAYOFF_D.blend

Flash is fully original, no original raster rehydration required.

## Whole 478-frame replay

    blender --disable-autoexec -b native/S07_COURT_F.blend --python-exit-code 97 --python scripts/render_packed_native.py -- --component court --first 1790 --last 2016 --misc-dir "$MISC_DIR" --output local-preview/S07-native
    blender --disable-autoexec -b native/S07_CLASSROOM_R2.blend --python-exit-code 97 --python scripts/render_packed_native.py -- --component classroom --first 2017 --last 2067 --misc-dir "$MISC_DIR" --output local-preview/S07-native
    blender --disable-autoexec -b native/S07_COURT_F.blend --python-exit-code 97 --python scripts/render_packed_native.py -- --component court --first 2068 --last 2176 --misc-dir "$MISC_DIR" --output local-preview/S07-native
    blender --disable-autoexec -b native/S07_PAYOFF_D.blend --python-exit-code 97 --python scripts/render_packed_native.py -- --component payoff --first 2177 --last 2255 --misc-dir "$MISC_DIR" --output local-preview/S07-native
    blender --disable-autoexec -b native/S07_FLASH_R2.blend --python-exit-code 97 --python scripts/render_packed_native.py -- --component flash --first 2256 --last 2267 --output local-preview/S07-native
    python3 scripts/compose_scene.py S07 --raw-frames local-preview/S07-native --font "$POPPINS_BOLD_TTF" --mp4 local-preview/S07-current-silent.mp4

No original reference footage enters this renderer or compositor. The accepted actual raw RGB receipt, portable exact replay comparisons, original physical guards/approval summary, geometry equality checks and privacy audit are in proof/. The transport archive contains the four raw Blender files; the ordinary recipes, manifests, verification code and evidence remain standalone. The original component approvals described in proof were visual and physical, not a claim that audio has been reviewed.

## Maintain the editable scenes

Canonical stock R6 identity check:

    blender --disable-autoexec -b native/S07_COURT_F.blend --python-exit-code 97 --python scripts/verify_native_identity.py
    blender --disable-autoexec -b native/S07_PAYOFF_D.blend --python-exit-code 97 --python scripts/verify_native_identity.py
    blender --disable-autoexec -b native/S07_CLASSROOM_R2.blend --python-exit-code 97 --python scripts/verify_native_identity.py

The full physical guard scripts read current phase manifests and check actual loaded geometry/support/contacts; they write separately to local preview:

    S7_DIR=local-preview/guards/court blender --disable-autoexec -b native/S07_COURT_F.blend --python-exit-code 97 --python scripts/s07_court_loaded.py
    S7_PAYOFF_DIR=local-preview/guards/payoff blender --disable-autoexec -b native/S07_PAYOFF_D.blend --python-exit-code 97 --python scripts/s07_payoff_loaded.py
    DAD_S07_HELPER_OUTPUT=local-preview/guards/classroom MISC_DIR="$MISC_DIR" blender --disable-autoexec -b native/S07_CLASSROOM_R2.blend --python-exit-code 97 --python recipes/helpers/verify_loaded.py
    DAD_S07_HELPER_OUTPUT=local-preview/guards/flash blender --disable-autoexec -b native/S07_FLASH_R2.blend --python-exit-code 97 --python recipes/helpers/verify_flash.py

Current source edit recipes for the two R2 helper components are provided with portable path-only adaptations; the four native timelines are authoritative, not derived from old rejected drafts. Classroom authoring additionally requires the exact locally authorized original immutable cast pack (digest pinned in cast/registry.json), canonical repo checkout, and local MISC directory. This local-only recipe outputs original face composites; do not commit its rehydrated outputs publicly.

    DAD_AUTHORIZED_CAST_PACK=/path/to/authorized/cast.blend DAD_CANONICAL_REPO=/path/to/pinned/repo MISC_DIR="$MISC_DIR" DAD_S07_HELPER_OUTPUT=local-work/classroom-rebuild blender --disable-autoexec -b --python-exit-code 97 --python recipes/helpers/build_classroom.py -- full
    DAD_S07_HELPER_OUTPUT=local-work/flash-rebuild blender --disable-autoexec -b --python-exit-code 97 --python recipes/helpers/build_flash.py

New tailored AP06 texture recipe and authorized CC0 lipstick original/credit are kept in recipes; no user source reference pixels. For prior actual native sources use the already-published sibling transport manifests from native_scene_manifest.json.
