# Pick Dad E4 + Son and S01–S03 native handoff
Three independently checked silent picture scenes, not audio or episode final. The E4 + Son cast file retains the original role geometry and joints; the only newer Son change is refined hair silhouette and authored jacket fabric. The gallery is for reuse, not an animated scene. Native components retain complete local camera and performance timelines covering all 764 source-native frames; they are not stills.

- S01: global F0000–0226, 227 frames, 540 × 960 / 60.
- S02: global F0227–0461, 235 frames, 540 × 960 / 60.
- S03: global F0462–0763, 302 frames, 540 × 960 / 60.
- Current generated-only previews (no source/reference clips or audio): `production-assets/renders/`, see the three scene files under `renders/pick-dad/`. Their exact names and SHA-256 are in the transport manifest.
- S04 in production remains outside this handoff. V1 final/audio and 1080 × 1920 / 30 fps delivery are not claimed.
- Judge gavel and wall clock: vinish.dev, CC BY 4.0, separate meshes normalized/oriented and given walnut/brass and updated clock dial/face. See `docs/ASSET_SOURCES.md` for original links, detailed credits and adapted components. Native altered set and authored fabric atlases are allowed production content. Font notices and pinned Town Story Engine notice are in `licenses/`. The separate GPL exporter is not a license for the FacePanel textures.

**Canonical donor scope:** Exact stock rig and legacy accessory geometry comes only from the already-published, user-designated project pin. Project-source notices are preserved. Some canonical accessory shapes carry game-platform provenance; this package does not assert a separate third-party license or new off-project redistribution rights. No new external unlicensed model was added.

## Restore and render
Use Python 3 and Zstandard CLI from the package path:

```sh
python3 scripts/restore_transport.py --group cast --output .
python3 scripts/restore_transport.py --group scene01 --output .
python3 scripts/restore_transport.py --group scene02 --output .
python3 scripts/restore_transport.py --group scene03 --output .
```

The material slots and exact numbered MISC states are retained, but the FacePanel raster bytes are not duplicated in this public package. Without authorized assets, these files open and can be edited with neutral face mats. To restore exact looks locally, extract your authorized face panel pack at the [canonical source pin](https://github.com/18032010thanh-stack/jaxstory/tree/80a4d152e7f34c38513b5b0d8279552b41dc468f/handoff/face), set `MISC_DIR` to the folder directly containing the `texture.####.png` files, and use the command below. Every loaded source PNG is SHA verified; do not commit the rehydrated local .blend.

```sh
blender --disable-autoexec -b native/S01_01.blend --python scripts/render_packed_native.py -- --component-first 0 --first 67 --last 67 --misc-dir "$MISC_DIR" --output local-renders
```

Render every component from `native_scene_manifest.json` in this way, setting `--component-first` and `--first` to that component's first source frame and `--last` to its last source frame. Output can be the same directory; global F maps to Blender local frame `F - component-first + 1`. The same face restoration tool can write a local cast file. Native full-frame visual outputs are sampled before captions/encoding; `scripts/compose_scene.py` is a portable review compositing recipe, not a promise of bit-identical H.264. The compositor consumes those same generated native frames and exact caption ranges, and requires a local Poppins Bold font with `--font`. Use the already published generated-only MP4 as the visual baseline.

The exact E4 and Son-only cosmetics, authored atlases, and original contact/arm-roll recipe code are in `recipes/`. These are authoring helpers for experienced Blender users; the rendered timelines already include them, so do not apply the same update twice. Where required, use the verified source pin as `repo/` relative to that recipe folder's parent. The authorized pack and original references/raw input pictures/audio are not bundled.

## Verified handoff
All ten scene components reopened in Blender 4.3.2, with one raw sample per component rendered after locally rehydrating the exact canonical MISC states. All ten samples matched the original production raw RGB exactly (maximum channel difference 0). All three review recompositions from the production native frames also reproduced their published MP4 SHA-256 exactly. This verification does not assert audio or a whole-episode final.

## Revised portable asset integrity
This corrected backup includes all four archive groups and replaces the earlier native transport; use the matching current TRANSPORT.json and its parts. Every canonical facial image slot, including older alternate naming conventions, is neutral until locally rehydrated. Every original packed facial image payload from all eleven input files was checked absent from the corresponding complete decompressed portable Blender file. All ten native timeline samples rerendered after authorized face reconstruction matched production raw RGB exactly. All four archive groups were checksum-restored. No episode/audio-final approval is implied.
