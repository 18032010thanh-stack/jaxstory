# JAX20 · Development library

[Library guide](../../LIBRARY.md) · [PNG evidence and run IDs](proof/index.json) · [Inspect stills](../../inspect_jax20.py) · [Cast mapping](../../series.json)

This library adds 5 cast entries, 15 set and action studies, 25 props and 4 effects. S01–S15 belong to AI1–AI3. AI4 has not delivered S16–S20. S numbers are study IDs. The original story hashes identify the owner's V2 briefs. The plans keep action cues, sources, contacts and sampling instructions. Pose snapshots superseded by scene code have been removed. No completed film or production approval is recorded by these files.

## Search and load

From the repository root, run the following lightweight commands.

```sh
python studio/catalog.py find jax20
python studio/catalog.py resolve jax20_magic_cart
python studio/catalog.py find father_new
python studio/catalog.py browse out/JAX-Studio-Assets.html
python studio/check_jax20.py
```

Within the normal studio drawing context, use the opt-in actor below. The runtime starts in jax_donut with the studio and engine directories on the Python path. The host owns camera setup and image export. Set and prop helpers can require the local stage object. Follow the calls in the associated scene. For new productions declare actual dependencies for the relevant set and use the five gates. Proof images and old episodes are excluded from unrelated study cache changes.

```python
from library.jax20 import actor
actor('father_new', m, 'smile', sit=False)

# Separate scene example, in an empty queue
from library.jax20.AI2.S08 import scene
scene.compose(96, 'house')
```

| Role | Design and source | Still |
|---|---|---|
| j | Original stage actor and clothing | [Father and son](proof/S01.png) |
| a, b | [Mimi](AI1/cast/mimi.png) and [Ziggy](AI1/cast/ziggy.png) use image textures on the torso and limb meshes | [Pair](proof/CAST1.png) |
| father_new | [Swept hair, silver temples, work uniform and badge](AI1/cast/actors.py). The tie belongs to S01. Use d as a friend in new work. | [S01](proof/S01.png) |
| lead_m, lead_f | [Orange and violet lead designs](AI1/cast/wardrobe.py). Both IDs are provisional. | [Pair](proof/CAST2.png) |

## Visual review

One primary 360 × 640 still per study plus seven opening checks and two cast plates. Select a row to inspect the source or the exact PNG. Renders came from GitHub Actions [first pass](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51763697960), [revised views](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51764072629) and [six final checks](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51764243974). Proof files persist here after temporary artifacts expire. This is a static asset review. Recheck changing contact, depth, sightlines, cut timing and original audio in the actual production.

| Code | Still | Visual decision |
|---|---|---|
| [S01](AI1/S01/scene.py) | [Family day](proof/S01.png) | Lower the wrist at the tie and leave the employee badge visible. |
| [S02](AI1/S02/scene.py) | [Domino run](proof/S02.png) | Enlarge contrasting pips on the stolen tile. Check the hiding gesture in motion. |
| [S03](AI1/S03/scene.py) | [Finish line](proof/S03.png) | Bib 27 crosses first. Jax watches the child. Root crossings at 563 and 577 are 14 frames apart. |
| [S04](AI1/S04/scene.py) | [Foley booth](proof/S04.png) | Light the front control and speaker separately from the covered button. |
| [S05](AI1/S05/scene.py) | [Lost and found](proof/S05.png) | [Opening](proof/S05-open.png) keeps Ziggy in frame. Include the bear next to the two prints. |
| [S06](AI2/S06/scene.py) | [Projection](proof/S06.png) | Show both sides of the heart and all three subjects. |
| [S07](AI2/S07/scene.py) | [Flag start](proof/S07.png) | Shorten camera distance to recover the runner and far track inside the clipping range. |
| [S08](AI2/S08/scene.py) | [Stage reveal](proof/S08.png) | [Opening](proof/S08-open.png) shows Mimi. Lower the audience and clear the space below the cart. |
| [S09](AI2/S09/scene.py) | [Cup stack](proof/S09.png) | Keep both lines of rules, the rim and the lit hand pad visible. |
| [S10](AI2/S10/scene.py) | [Bus window](proof/S10.png) | Offset Ziggy to reveal the cheering group and stop marker. |
| [S11](AI3/S11/scene.py) | [Lowered hoop](proof/S11.png) | [Low opening](proof/S11-open.png) includes the ball. Recheck the rebound sequence. |
| [S12](AI3/S12/scene.py) | [Gift box](proof/S12.png) | [Opening](proof/S12-open.png) faces the cabinet. Keep BEN and the display visible. |
| [S13](AI3/S13/scene.py) | [Weather feed](proof/S13.png) | [Opening](proof/S13-open.png) clears the placard from the contact. The return monitor is small in the wide view. |
| [S14](AI3/S14/scene.py) | [Toy race](proof/S14.png) | [Opening](proof/S14-open.png) clears shelving and separates the two rivals. Keep beams out of the overhead shot. |
| [S15](AI3/S15/scene.py) | [Bakery](proof/S15.png) | [Opening](proof/S15-open.png) moves the sink out of the pushing path. The handwash insert needs a separate motion check. |

## Sources

Adapted from owner-supplied JAX20 AI1, AI2 and AI3 returns using the studio base at 23b8a699e2be15a8c19c8d0011979b57fda9c6ba. The new procedural props and painted clothing are project materials. Keep the original [engine notice](../../../jax_donut/Town-Story-Engine-LICENSE.txt), avatar terms, [fonts](../../../jax_donut/A/fonts/), and [Kenney food](../ep04/README.md) and [furniture](../ep05/README.md) credits. No external building photographs are included. The sources array in each plan records design references supplied by the contributor. No blanket redistribution rights are asserted.
