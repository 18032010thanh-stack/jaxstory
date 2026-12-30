# JAX Storytime — approved cast reference library

Owner-approved character appearance, 2026-12-30. These are actual Blender cast turnarounds, not source video screenshots or generated facial replacements. 94 full-size JPEG image exports, 50 cast entries including story variants and reserved Dad.

| Set | Actors / entries | Images |
| --- | --- | --- |
| [Teacher C6](Teacher-C6/) | 14 characters, 2 groups with front/profile/rear | 6 |
| [Slipper E](Slipper-E/) | 13 characters + two explicit story states | 45 |
| [Pick Dad D](Pick-Dad-D/) | 21 entries, including 10 football brothers and reserved muscular Dad | 43 |

Start with [cast-index.json](cast-index.json) for IDs, visual identity, costume and state information; [image-manifest.json](image-manifest.json) records dimensions, JPEG SHA-256, and true Blender PNG render SHA-256. Teacher image groups are listed left-to-right in the cast index. Slipper 000/090/180 = front/profile/rear. Pick Dad F/S/B = front/profile/back (ten football brothers only have front views).

## Reuse
- Base assets and original rig/Misc: pinned [studio source commit 80a4d15](https://github.com/18032010thanh-stack/jaxstory/tree/80a4d152e7f34c38513b5b0d8279552b41dc468f). Original R6 body pivots from `assets/cast/jax/avatar.json`, original muscular rig from `lab/Dad-Tank-V2.blend`, genuine expression system `handoff/face` and `lab/v2/face.py`. Source-specific hair, palette and costume are authored layers, not claimed original complete source asset. This library does not change existing licensing. Review upstream provenance before redistribution.
- Preserve a stable actor ID, correct rig, head attachment, rest proportions, hairstyle, costume and accessories across shots. Only pose, gaze, existing Misc expression, and explicit story-state changes may vary. Never rebuild a person per frame or deform them to make camera framing fit. Son is not Dad; actual Dad uses muscular rig.
- Build all cast before shots; compare source and actual render at the same timestamps. Judge narrative/comic timing, camera and movement, not pixel-perfect matching. Reject detached head/face and architecture intersections. Only source-intended small held-prop penetration may be acceptable.
- V1: acting and continuity; V2: modest graphics upgrades without changing acting. Independent shot QA, check 3–5 frames on each side of cut, full video playback, then reopen clean and rerender. Cast approval is **not** episode/shot approval.
- Original user-supplied video frames/audio and comparison boards are not included in this public library. Packed Blender cast files remain in the owner’s separate handoff; use those through authorized access for exact reuse, rather than rebuilding solely from pictures.
