# Jax Studio asset library

[Preview sheet](library/catalog/previews/contact.jpg) · [Original story guide](SCENES.md) · [Motion gallery](library/motion) · [Known issues](history/incidents)

## Current production

Look up existing items during preparation. Register only assets used in the completed film at step 5 of [the production gates](automation/PIPELINE.md). Start with the conflict and its consequences. The EP05 assets are optional references. Do not turn a praised joke, transition or share into a recurring story requirement. Read [owner decisions](../OWNER_DECISIONS.md). Check the live inventory with `python studio/catalog.py check` and `python studio/catalog.py uses rapid_subscribe`. Historical counts below refer to earlier snapshots.

## JAX20 cast and reusable sets

[Study guide, current stills and credits](library/jax20/README.md) · [Opening review](library/jax20/proof/index.json)

Search with `python studio/catalog.py find jax20`. Filter by AI1, AI2, AI3 or approved looks in the offline browser. Wardrobe details include an offline PNG download. Five AI1 looks are approved across all sets. Use `jax20_set_s01` through `jax20_set_s15` independently of the studies. Historical appearance IDs and rejected shot records remain available in the historical filter. Check the actual usage log separately. Log actual film usage only after review.

## Browse and reuse

Download the **studio-kit** artifact from a recent successful [library check](../.github/workflows/studio-checks.yml) or run these commands at the repository root.

```sh
python studio/catalog.py browse out/JAX-Studio-Assets.html
python studio/catalog.py find "sour lips"
python studio/catalog.py uses sofa
python studio/catalog.py resolve scene_ep04_sour_face
python studio/templates/story.py ep04_lemon ep04_sour_face
```

Open the HTML locally. It embeds previews, works offline and links back to GitHub for code and models. Search by name, action, shot, performer, alias or ID. Filter by category, episode or available preview. Each card lists the source, reuse notes and recorded uses. Results include both animated motion samples and stills. A card without an image can still refer to working code.

The historical EP05 V2 snapshot has 265 entries including 85 shot recipes. Use `ep05_downtown`, `ep05_paper_tank` and `ep05_director` with the story compiler. See the [new usage index](episodes/ep05.usage.json) and [asset credits](library/ep05).

The EP04 approval snapshot has 184 entries including 59 shot recipes. The 33 [EP03 V2.1 recipes](templates/scenes.json) retain their original names and IDs. The 26 EP04 recipes use an ep04_ prefix. Their stills come from the midpoint of each shot in the [approved review](history/ep04_v31/review.jpg), located with [review_frames](history/ep04_v31/timing.json). Replaying a shot retains its source screens, timing and props. Plan new story beats and mix separately.

## Assemble a set

| Module | Reusable pieces |
|---|---|
| [Furnishings](library/furnishings.py) | Sofa, bookcase, floor lamp, plant, rug, gift, TV console |
| [Access](library/access.py) | Gate, posts, button, angle, status light and goal |
| [Tabletop](library/tabletop.py) | Tripod, ice cream stack and 16 [Kenney models](library/ep04) |
| [Materials](library/materials.py) | 12 shader presets including five [CC0 maps](library/surfaces) |
| [Awards](library/awards.py) | Silver 100K, gold 1M, diamond 10M, custom star 50M and the original EP03 red diamond 100M |

These are Jax story props. The milestones describe the studio collection. They do not promise eligibility for a real award. Keep the locked cast unchanged. In an initialized renderer with a world transform m, use `sofa(m)`, `prop('lemon-half', m)`, `paint('box', m, 'oak')` or `award(m, 100000)` from the appropriate module. The original sofa in home.py retains its anchor. Check the empty set, sight lines, hands, props and adjacent frames in preview before final export.

## Usage and automatic registration

- [EP03 V2.1](episodes/ep03v2.usage.json) and [EP04](episodes/ep04.usage.json) declare assets by shot. The timeline supplies half-open frame ranges. The browser shows inclusive endpoints. Older records may only identify sample frames. Treat these as documented uses. A blank history cannot prove absence.
- [Registry](registry.py) reads the preset and award keys, [kit declarations](library/catalog/kit.json), the verified Kenney subset, and files named `*.asset.json` under library/. For new third-party models, check the source and license before use. The Kenney digests apply only to the approved subset.
- Add one declaration alongside a new reusable asset. The filename supplies its English lookup name. A declaration for a new lamp could look like the following once its source exists.

```json
{
  "category": "props",
  "source": "studio/library/lighting.py",
  "entry": "desk_lamp",
  "license": "Original studio geometry",
  "notes": "Pass the desk transform. The base sits on the tabletop."
}
```

Save as `desk_lamp.asset.json`. Add a source URL and any required credits for outside work. Supply a repository-relative `file` for a model and optionally a `preview`. A reviewed still in `library/catalog/previews/desk_lamp.jpg` is discovered by name. The registry generates a stable UUID from the name. On a rename, keep the original UUID in `id` and add the previous name to `aliases`. Use the CLI rename command only on stored catalog JSON entries.

- When a new episode is ready, include NAME.json with frame_count, NAME.py with frame(), NAME.scenes.json and NAME.usage.json under episodes/. The registry adds shot recipes and checks declared references. Include every shot, using an empty list if no assets have been recorded yet. Automatic discovery depends on these declarations. It cannot identify every visible object in a movie.
- Run `python studio/catalog.py check` and `python studio/check_original.py`. The [Actions check](inspect_kit.py) renders separate previews and checks the sofa inside the original room. Inspect new images before adding them to catalog/previews. The UI regenerates on the next library check.

After recording a studio-reviewed master, use `python studio/index_review.py ep05` with its episode ID to refresh only the available reviewed midpoints. Run `python studio/catalog.py check` and `python studio/catalog.py browse out/JAX-Studio-Assets.html`. Keep the source sheet, timing and credits.
