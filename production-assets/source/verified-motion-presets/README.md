# Verified original-stock Pick Dad motion presets
Seven role-specific, native local-joint pose/phase extracts from an independently passed complete-scene retake, S04 H2 E4_SON. The extract was made read-only from the verified original packed courtroom scene and its actual loaded-support proof. Native 60fps; 90 pose rows total. These are examples of **verified source motion**, not production-ready movement on arbitrary rigs/floors, and do not replace source animation work.

| Sequence | Immutable role | Native reference range | Rows |
|---|---|---:|---:|
| Planted pivot | PD_AP03 | 764–771 | 8 |
| Pure sagittal short advance | PD_AP03 | 772–787 | 16 |
| Pure sagittal short advance | PD_AP04 | 1164–1179 | 16 |
| Handed gavel strike/rebound | PD_SON_JUDGE | 1120–1125 | 6 |
| Real card raise | PD_AP03 | 863–880 | 18 |
| Panic, held-card tuck, source fall | PD_AP03 | 1130–1154 | 25 |
| Supported seated stock pose | PD_SON_JUDGE | 980 | 1 |

## How to reuse
- Check immutable actor ID, exact rig hash and original rest/pivots/scales. Keep the original rotation mode active (Quaternion where specified) and drive existing stock joints, not new limb geometry or dimensions.
- Local joint rotations and support phases can seed a new performance. Root displacement in the JSON is **illustrative source context**, never a promise of valid contact on another set. Wheel/ground height, real sole geometry, planted rails, hand-held props, seat support and body/environment clearance must be solved again on the actual target.
- The gavel is an actual held prop; striker height and rebound depend on real desk geometry. The card is a dimensional held prop; mount/clearance must be retested on the target. The source fall is an intentional fictional cartoon cue, not a walking-air pose.
- Same-frame source comparisons, complete scene motion, actual fresh-packed support/collision checks and reproducible clean renders remain required. A saved action or successful render alone does not pass QA.

## Reproduce the source extraction
Use your authorized **exact verified S04 H2 courtroom packed source**, its gait proof, full-native proof and immutable cast registry. Inputs are not bundled with these presets. The extractor opens no browser, fetches nothing, and does not save or modify the loaded source file.

Example command:

    blender -b /path/to/verified-court.blend --python-exit-code 1 --python extract_verified_stock.py -- --gait-proof /path/to/actual_gait_repair.json --full-native-proof /path/to/full_gate.json --immutable-registry /path/to/registry.json --out reproduced.json

The shipped JSON records the original packed source SHA-256; exact byte-for-byte reproduction of this JSON requires that source. Do not substitute a neutral-placeholder source and then claim its different source-file hash was the original. The portable extractor uses only explicitly supplied input paths and actual loaded stock transforms; it contains no embedded source frame, audio, raw face or image file.
