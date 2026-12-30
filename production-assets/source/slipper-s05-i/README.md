# Slipper S05-I principal authority and chase

Independently accepted coherent silent picture scene S05-I: native F1283–1602 inclusive, 320 frames, 432×768, 60 fps. Actual native silent review MP4 is stored separately at production-assets/renders/slipper/scene05-I-silent.mp4. The approved actual checksum and gate are recorded in payload/locked/SCENE05_APPROVAL.json.

- F1384–1438 and F1481–1602: 177 corrected native authored picture frames for the reveal, gesture, clearer slipper shape, chase and depth isolation.
- F1283–1383 and F1439–1480: 143 exact retained native decoded picture frames from previously verified H; the authoritative approved MP4 retains those pixels. S05 uses the historical verified S04-O outgoing setup because current S04-Q's native tail and actual last pose are unchanged. Both Q's current scene and O's historical dependency remain checksum-gated.
- Exact approved procedural camera/motion configuration, canonical stock R6 footplant helper, authored brick/grass/tile textures, outgoing continuity, and the production word-by-word picture captions are included. No private reference pictures, source video, audio, or rejected source variants are included. No new specialty prop is needed beyond the licensed props in earlier packages.

## Restore and render

Use the exact previously published S01–03 source, S04-O source, and S04-Q correction package. BASE_REQUIREMENTS.json pins all three manifests. Use Blender 4.3.2, Python 3.10+, NumPy, Pillow, Git, FFmpeg; supply a separate authorized canonical jaxstory checkout at revision 80a4d152e7f34c38513b5b0d8279552b41dc468f. Keep autoexec disabled. The wrapper checks every dependency, restores genuine MISC/hair only locally from canonical assets, and generates the scene in a disposable temporary location without changing previous packages.

    python render_s05_i.py --base /path/to/slipper-s01-03 --o /path/to/slipper-s04-o --q /path/to/slipper-s04-q --repo /path/to/pinned-jaxstory --out ../s05-smoke --smoke
    python render_s05_i.py --base /path/to/slipper-s01-03 --o /path/to/slipper-s04-o --q /path/to/slipper-s04-q --repo /path/to/pinned-jaxstory --out ../s05-build
    python render_s05_i.py --base /path/to/slipper-s01-03 --o /path/to/slipper-s04-o --q /path/to/slipper-s04-q --repo /path/to/pinned-jaxstory --out ../s05-local --hydrate-only S05_I_F1388
    python render_s05_i.py --base /path/to/slipper-s01-03 --o /path/to/slipper-s04-o --q /path/to/slipper-s04-q --repo /path/to/pinned-jaxstory --out ../s05-local --hydrate-only S05_I_F1580

The complete procedural motion is driven by scene05_principal_I.py and S05_I_motion_config.json. The two native split Blender files hold editable **sample poses**, not a full keyed timeline. The helper verifies their chunks and reconstructs the exact portable pose, then rehydrates original face textures locally. These original texture pixels are not copied into distributable snapshots.

The raw authored native PNGs are rendered into S05/, and the exact production captions are composed into S05_captioned/. A full replay produces S05_I_captioned_replay_silent.mp4 (direct render and caption re-encode). The approved MP4 instead was assembled from already-verified decoded native components, so exact encoded bytes are not guaranteed in the replay. The approved frame receipts record decoded RGB hashes of the actual authored raw and captioned PNGs only. Read SMOKE_TEST.json for measured portable clean replay evidence and APPROVED_PHYSICAL_PROOF.json for the independent production gate. Picture-only, no final episode/audio/V2 approval is implied.

## Credits

All earlier licenses remain in the S01–03/O packages. New school surfaces and their three texture maps are authored within this project. Visible production captions use unmodified DejaVu Sans Bold, from [DejaVu Fonts](https://dejavu-fonts.github.io/License.html), distributed under the same license/copyright notice already included in the S01–03 base at assets/special/fonts/LICENSE.txt. No new downloaded third-party model.
