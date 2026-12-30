# Teacher C6 — production cast and rig provenance

Source pin: repo `18032010thanh-stack/jaxstory`, branch `studio/jax-storytime`, commit `80a4d152e7f34c38513b5b0d8279552b41dc468f`.

Canonical body donor: `assets/cast/jax/avatar.json`. The role mesh/pivot hierarchy is preserved exactly: Torso, Head, Left Arm, Right Arm, Left Leg, Right Leg. The name of a donor is not the identity of a story role. Reuse the approved Teacher C6 collection for each semantic role; do not regenerate a different actor from each camera reference.

Use project source `lab/v2/face.py`, `handoff/face`, `scripts/stage.py`, cast assets and original project face-panel Misc images through the established face workflow. Approved hair, outfit materials, six stock parts, proportions, role scale, accessories and UV projection are fixed. Pose and actual Misc state may change; source-defined story transformations (Davis's later pallor) are explicit exceptions to material state only. The original muscular Dad is a separate asset, not the Teacher or Principal.

Each role's original mesh and local pivot are checked on clean reopen. Character turns do not change body dimensions or replace a head. Props are attached to the intended role/parent and independently validated in close views. Scene scale and camera solve framing instead of reshaping the approved character.

## Approved cast identity registry

| Semantic role ID | Role / identity cue | Fixed role scale |
|---|---|---:|
| `TCH-LEAD` | Lead — black zip distressed dress and pointed black fringe; branch Jax accessory recolored and cosmetically dressed | 0.91 |
| `TCH-DAVIS` | Davis — teacher brown side sweep, green V knit, red tie, khaki, wearable LED and black headset; local source-matched look | 1.00 |
| `TCH-PRINCIPAL` | Principal — local original-R6 bald adult with clear black rounded-corner spectacle frame, gray fibred mustache accessory and navy suit/tie | 1.04 |
| `TCH-ORANGE` | Orange — long central part orange hair and blue jacket over stripe; local source-matched hair | 0.87 |
| `TCH-REDHEAD` | Redhead — red spiky hair and pale four-leaf graphic on black shirt | 0.87 |
| `TCH-STRIPE` | Brunette — warm skin, long dark hair, mint/white-sleeve loose striped shirt and pink bottom | 0.86 |
| `TCH-BLAZER` | LeftStudent — straight brown hairstyle on branch Theo donor geometry; gray blazer and dark skirt blocks with source red detail | 0.87 |
| `TCH-SPORT` | Sport — warm tan school pupil, dark cafe swept-up style distinct from Davis, red sports shirt with white piping and chest crest, dark shorts | 0.95 |
| `TCH-BLOND-DARK` | BlondDark — gold-blond branch donor hair, dark green jacket with chest gold accent, warm tan trousers | 0.88 |
| `TCH-BLOND-WHITE` | BlondWhite — hay-blond crown, pale closed jacket and neutral trousers, matching rear row | 0.88 |
| `TCH-NERD` | Nerd — bumpy black hair and signature N3RD white bib, black straps and sleeveless | 0.95 |
| `TCH-CAT` | CatBlack — side-swept long black fringe and small cat accessory above crown, black top and check cuffs, light lower face | 0.91 |
| `TCH-PLAID` | AuburnPlaid — short auburn hair, purple plaid shirt and mottled sleeve, light skin | 0.90 |
| `TCH-SKY` | SkyBlue — short black coarse swept hair and sky-blue shirt, distinct brown-tan skin | 0.90 |

Character name, asset source and role ID are separate records. Maintain these entries across scene loads.
