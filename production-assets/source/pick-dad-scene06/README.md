# Pick Dad S06 Court F / Field G current native source

Independently passed complete visual scene and exact S05 seam. F1487–1789 inclusive, 303 native output pictures at 60 fps (5.05 seconds), 540 × 960. Actual-generated silent preview production-assets/renders/pick-dad/scene06-FG-silent.mp4, SHA-256 b1efc0981dc180da0ce567ef7815c47db83fe96443117cabc6d857b2f2d4fca8. This is the current scene visual gate, not full episode or audio/final format approval.

This source release contains two actual fully native animated timeline components, not isolated still poses: Court F local frames 1–303 (global F1487–1789), whose live pictures appear F1487–1625 and F1742–1789 and whose physical characters continue moving through the offscreen fantasy; Field G local frames 1–116 (global F1626–1741). Together 187 visible court +116 field=303 actual native scene pictures. The full packed current authoring copy includes all stock joints, existing native F-curves, original props, materials, camera tracks, geometry and ownership. Neither rejected earlier court/field drafts nor an obsolete multi-version build chain is needed.

The fantasy uses the same original Son / PD_SON_JUDGE with the approved nonbranded red sports kit, and same original ten brothers, original hair geometry and exact approved rigs. Applicant 5 / PD_AP05 is a separate cyan-polo coach, never substituted with Son or obsolete alternate Applicant 5 football role. The new true dimensional football is Mint Modeler's [Classic Soccer Ball (CC0)](https://mint.gg/free-3d-models/classic-soccer-ball). Original scene uses one real 19,732-triangle football mesh with embedded PBR source data. The original licensed GLB, source grant and credit are in recipes/props/football. Own authored field/goal/trees, jersey/leg/coach atlases, grass/sky and current editable geometry are preserved. No external set or substitute donor models used. Retained prior canonical cast/prop assets are same project reuse, not a new blanket independent third-party redistribution grant.

### Restore the native Blender timeline

Python 3 + Zstandard CLI (128 MiB decode window) + Blender 4.3.2, local authorized extracted MISC textures and Poppins Bold (OFL, copyright notice included).

    python3 scripts/restore_transport.py --group scene06 --output .

The current files retain scalar-color placeholders for every original numbered MISC head-state raster, including legacy Mom, applicant and brother aliases/duplicated head slots. Local authorized rehydration verifies the source PNG SHA and reconstructs each exact composite; no original raw face images have been copied publicly. MISC_DIR is the user's authorized project source extracted original textures/Misc directory at canonical pin 80a4d152e7f34c38513b5b0d8279552b41dc468f. No raw user reference images/video/audio, private source-vs-actual pairs or internal paths are included. To edit with original expressions, restore separately and keep the rehydrated files local:

    blender --disable-autoexec -b native/S06_COURT_F.blend --python-exit-code 97 --python scripts/relink_project_misc.py -- --misc-dir "$MISC_DIR" --output local-work/S06_COURT_F.blend
    blender --disable-autoexec -b native/S06_FIELD_G.blend --python-exit-code 97 --python scripts/relink_project_misc.py -- --misc-dir "$MISC_DIR" --output local-work/S06_FIELD_G.blend

### Render all 303 generated current native pictures and compose the silent scene

    blender --disable-autoexec -b native/S06_COURT_F.blend --python-exit-code 97 --python scripts/render_packed_native.py -- --component-first 1487 --first 1487 --last 1625 --misc-dir "$MISC_DIR" --output local-preview/S06-native
    blender --disable-autoexec -b native/S06_FIELD_G.blend --python-exit-code 97 --python scripts/render_packed_native.py -- --component-first 1626 --first 1626 --last 1741 --misc-dir "$MISC_DIR" --output local-preview/S06-native
    blender --disable-autoexec -b native/S06_COURT_F.blend --python-exit-code 97 --python scripts/render_packed_native.py -- --component-first 1487 --first 1742 --last 1789 --misc-dir "$MISC_DIR" --output local-preview/S06-native
    python3 scripts/compose_scene.py S06 --raw-frames local-preview/S06-native --font "$POPPINS_BOLD_TTF" --mp4 local-preview/S06-current-silent.mp4

Only actual source Blender native frames and original authored caption cues enter this compositor. Exact timing, original H.264 60 fps preview encoding and path mapping are recorded in native_scene_manifest.json.

### Native source checks and reusable material authoring

The supplied registry guard rechecks original R6 mesh/pivot identities (Court eight roles; Field twelve roles including Son, coach and ten siblings). Current source geometry checker compares every one of 303 native Court states / 116 Field states, exact raw rest geometry/UV, original hierarchy and complete native animation key/handle/interpolation against an optional locally authorized original input, without exporting original raster bytes. Example:

    blender --disable-autoexec -b native/S06_COURT_F.blend --python-exit-code 97 --python scripts/verify_native_identity.py
    blender --disable-autoexec -b native/S06_FIELD_G.blend --python-exit-code 97 --python scripts/verify_native_identity.py
    blender --disable-autoexec -b native/S06_FIELD_G.blend --python-exit-code 97 --python scripts/verify_current_geometry.py -- --component field --original /path/to/authorized/field_candidate.blend --output local-preview/field_geometry_check.json

The original production F revised-scope native camera/palm checks reject actual environment crossing, other actors, original own arms/head, forbidden distal torso and camera-inside-solid, including native and source-matched subframe camera sweeps. Field guard checks all 116 actual native poses, supports and clearances against real ground, real mesh football, original characters, architecture and camera. These are current-only physical checks; unchanged Court full prior production checks are preserved via exact loaded 303-state native equality, not by bundling superseded working files.

    blender --disable-autoexec -b native/S06_COURT_F.blend --python-exit-code 97 --python scripts/court_final_scope_guard.py -- local-preview/guards
    blender --disable-autoexec -b native/S06_FIELD_G.blend --python-exit-code 97 --python scripts/field_full_guard.py -- local-preview/guards

Current original authored material atlases and a small original authored input needed by the cyan-polo recipe are in recipes/authored_current_materials. Their exact SHA values are pinned in native_scene_manifest.json. Deterministic current material regeneration scripts (no source image sampling or previous scene dependencies) write separately:

    python3 recipes/authored_current_materials/regenerate_current_shirts.py --output local-preview/materials
    python3 recipes/authored_current_materials/regenerate_current_legs.py --output local-preview/materials
    python3 recipes/authored_current_materials/regenerate_current_field.py --output local-preview/materials
    python3 recipes/authored_current_materials/regenerate_coach_polo.py --own-source-dir recipes/authored_current_materials/coach_authored_input --output local-preview/materials

These do not alter the current native rigs or current timeline. The ready native scene remains authoritative for every current visible cue. Prior same-project props, credited CC0/CC BY assets and authored textures already packed in this exact timeline retain their original provenance.

### Existing original project asset provenance

The exact court prop states are part of the authoritative native timeline. Prior same-project publicly staged packages retain their original authoring/source records: production-assets/source/pick-dad/ for existing original C6-equivalent immutable stock role registry, canonical costume assets and documented gavel/clock credits; production-assets/source/pick-dad-scene04/ for the approved H2 court, actual authored prior Polaroid and licensed CC0 forest teddy; production-assets/source/pick-dad-scene05/ for prior H4b court and original authored phone built from rones CC0 vector. The prior Polaroid graphic and raster sign are original authored scene graphics (no original footage pixels). Current invitation board is native 3D white board and text, not copied screenshot. The project-pinned original geometry/identity and same-project reuse stay unchanged. No additional music or audio is included.

## Verified portable backup and source replay

Both native members checksum-restored exactly. Complete private raw-binary facial payload audit: Court original 23 distinct packed facial payloads absent, 25 neutral ID-pinned slots; Field 20 distinct original payloads absent, 28 neutral slots. No original raw raster aliases (including current Mom and ten brother aliases), unknown used head images, source media or private path residue. All 26 actual comparison raw renders (18 Court, 8 Field) freshly regenerated from the restored native source and authorized original MISC were RGB-identical to actual independently verified production.

Actual loaded rest geometry, parent topology, UVs, original role IDs, all material/image-slot state, camera, visibility, every native object transform and animation key/handle/interpolation matched the authorized originals across all 419 stored native states: 303 Court, 1048 objects, 64 keyed actions; 116 Field, 438 objects, 115 keyed actions. All eight Court role rig hashes and twelve Field original role rig hashes match the approved registry. Source confirms exact PD_SON_JUDGE red kit, PD_AP05 separate cyan original coach, all ten original brother role IDs, true 19,732-polygon football.

Rechecked current Court F 51 changed camera/stock-palm native frames and 110 associated camera subframes with no actual environment, other-role, original own-arm/head, distal-palm-torso or camera-inside-solid flags. Rechecked all 116 Field poses with no unsupported people/ball, cross-actor, arms/head, environment, ball-body or camera flags. Actual measured ball lower gap remains ~0.002 units; all original evaluated body supports range 0.00199945–0.00200025 actual native units. Original court offscreen continuity remains present in the 303 native states, and all original prior production physical checks are preserved by exact state identity. All ten final original current authored material images reproduced byte-exact from the included authoring recipes. Full 303 actual native pictures with exact current caption cues reassembled to the exact existing published silent MP4 SHA. This proves editable source and native replay preservation, not a separate second full 303-frame visual rerender or audio signoff.
