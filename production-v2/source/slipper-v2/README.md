# Slipper V2 native scene source

A new production edit, not a re-grade of the V1 MP4. Slipper V2 preserves the original magical chain and canonical stock cast, while changing camera angles and building character intention through new paced reactions. 1653 native pictures at 30 fps, 55.10 seconds versus V1's 46.00. The source MP4 is not used for rendering.

- S01: low sole-first geometry, separate mint Mom exits, Son's wary head/free shoulder pause; actual supported sole-to-palm transition and same child changing into Mom.
- S04: held caller display and a new quiet bully head reaction; preserve each of the original three well-separated desk bounces.
- S07: muddy shoe reveal then reverse to actual original bulky Tank Dad's emotional retreat; preserve same separated wall aperture, grounded chores and single medal custody.
- S08: a new two-character composition shows mint real Mom and black-outfit borrower, visibly opposite transformations, same blue sole/red-and-gold award retained; actual palm catch followed by an added relieved Son response and real Mom button.
- Visuals: actual world-lit Workbench stage with contact cavity and carefully held base skin tones; V2 does not contain reprojected reference screenshots or upscaled V1 pixels.
- The original-only three S07 specialty prop fallbacks remain provisional, no downloaded substitutes or new third-party rights. Existing CC0 assets and DejaVu credits remain in their pinned V1 package.

## Rebuild

Use exact V1 commit 528cd2dfec61b8ef20bd9cd8731ceacacb4be310 on the snapshot branch. Obtain authorized canonical checkout 80a4d152e7f34c38513b5b0d8279552b41dc468f. Repository checked local canonical head, full Slipper source MANIFEST.json package locks, and prior H outgoing RGB proof before staging. This source release does not include rehydrated face/hair rasters, raw reference audio/picture, credential material or generated packed local runtime objects.

Blender 4.3.2, Python with NumPy/SciPy/Pillow, FFmpeg and zstd:
 
    python prepare_slipper_v2.py --v1 /path/to/pinned/V1 --canonical /path/to/authorized/pinned/canonical --out local-runtime
    python audio_v2.py --audio-source /path/to/V1/production-assets/source/slipper-audio-original --out local-original-audio
    blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 97 -P render_v2.py -- --run local-runtime --component 01 --out generated-native/01

Repeat 01–16 into separate folders, QA complete coherent scenes first. Stage 08 SPA emits actual depth three-pass liquid pictures; assembly executes actual native linear RGB blend. The --sample option makes local diagnostics, not a whole-scene gate. --width 432 is a down-sized true Blender render and never a source for 1080.

    python assemble_v2.py --raw generated-native --audio local-original-audio/Slipper_V2_original_picture_sync_master.wav --out Slipper_EP01_V2_NATIVE1080_candidate.mp4

Project provenance: same exact V1 original audio-synthesis method, not rendered from source audio. Original 107 retimed action cues plus four added original-cue variations. Original candidate 2,644,800 48k stereo samples. No perceptually heard audio claim. V2 proofs and source do not revise owner acceptance of V1 audio or specialty props.

## Whole scene timeline

| Scene | Inclusive output f | Function |
|---|---:|---|
| S01 | 0–177 | Temptation, physical contact, transformed identity |
| S02 | 178–273 | The real Mom goes to spa |
| S03 | 274–446 | Autonomous return established |
| S04 | 447–746 | Laugh and reverse, desk bounces |
| S05 | 747–906 | Principal challenge and chase |
| S06 | 907–1072 | Robbers and same sole medal |
| S07 | 1073–1443 | Dad, muddy shoes, comic wall aperture, chores |
| S08 | 1444–1652 | Recall, restoration, same-sole catch, relief |

Verified current scope: first actual complete S01 432×768/30 review preview, 178 decoded frames, SHA-256 ac5daf77eb63d85593d354341fc00cc29f8482fd1b258a43993c2a65701b695b, independent picture/physical and muted story scene pass. Opening physical proof checks all 98 actual evaluated original states, no leg/stair surface intersections (new inserted action affects only head/free shoulder/camera). Proof can be regenerated with guard_opening.py. Latest native and full audiovisual QA remain separately required; no owner final claim.

