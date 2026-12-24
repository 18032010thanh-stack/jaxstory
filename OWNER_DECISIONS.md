# Jax Studio | Current owner decisions

These decisions supersede earlier batch notes. They do not start production.

## Cut selection

Use the **original [EP05 V1 · Zero Budget](https://raw.githubusercontent.com/18032010thanh-stack/jaxstory/4402c8c00c46c3d9acc505ac217f8386910d1c32/JAX-EP05-V1-Zero-Budget-1080p.mp4)** unchanged. [Archived checks](studio/history/ep05_v1/) · [Exact V1 source](https://github.com/18032010thanh-stack/jaxstory/tree/6777ea27a8e30ed229b4ea6a0915b2edea7a84a3). The active EP05 renderer describes V3. Do not rebuild V1 from it or backport the newer click, transitions or buildings. Leave EP01–04 intact.

EP05 V2 and V3 are historical alternatives. The owner rejected EP06 and EP07, including both V1 and V2 of each. Exclude them from use, publication and story templates. Preserve [past review evidence](studio/production.json) and the source archive.

EP08 V1 and V2 are archived. For V3 the owner requested the first three seconds of the Christmas reference followed by distinct challenges, with gingerbread in just one round. Prioritize readable weight shifts, catches and reactions. Use R15-style articulated joints where the rigid rig constrains movement. Preserve the familiar faces and clothing. Keep the uploaded source private.

The owner selected idea 1, Don't Ring the Bell, for EP08 V3 and requested a fresh production without earlier EP08 code. Dad intercepts the orange, bites the gingerbread man and takes a pancake to the face while protecting the bell. Jax rings it in the morning and hugs Dad. The new cut restages the opening with Jax and the EP01 family. The owner selected the idea. Final review was performed by the studio.

## Process

Use the [five production gates](studio/automation/PIPELINE.md). Python records the current state and GitHub Actions checks it before building. n8n is optional monitoring only. The owner chooses between exactly two original concepts before production. Once the choice is explicit, the studio handles preparation, previews, final review and archiving. Only the owner can sign a waiver for one episode and step. Their signing key has no expiry.

Use compact sets and prioritize the opening incident, Jax's reaction and the payoff. Review critical shots together. One or two preview rounds will often suffice. Fix readability or continuity problems visible at normal speed. Accept incidental overlap with hair, a hand or part of a display. Composite captions and comments in post. Keep in-world labels tied to the action. Check existing assets before building and register only items actually used after the cut is complete.

## Story and sound

- Jax’s world includes family help and everyday discoveries. A strong opening can come from affection, curiosity or a problem. Rival characters are optional. For EP08 the owner selected the gingerbread challenge, Mom catching the plate and Jax sharing the last cookie. For V2 the owner selected The Pillow Save and asked for a much larger cookie and a readable comic fall. Keep the Christmas challenge and the pillow reveal specific to this story.
- When a story features bullying, show the harm, give Jax time to react, then let his choices earn the reversal. Avoid inviting the viewer to laugh at the victim. Humor is optional and secondary. A compliment belongs to its context unless the owner explicitly makes it a rule.
- Do not repeat the nose, cone or moustache device under a different prop. Avoid defaulting to the same phone pullback, Ace sharing and a timed payoff. Use a transition only when it reveals something useful. Keep the set economical and leave the buildings alone.
- For each episode start a new sound timeline. Design the action effects from scratch. Place each voice reaction, silence, level change and accent against this episode's performance. Reuse the permitted music and isolated library vocal reactions. Keep the mouse action. Do not import a prior mix, effects sequence or fixed reveal and bell combination. Listen through the final cut with picture before signing off on sound.
- The historical EP06 and EP07 shots from share through breakout both last 44 + 62 + 58 frames. See [EP06](studio/episodes/ep06.md), [EP07](studio/episodes/ep07.md) and [their shared mixer](studio/mix_short.py). Do not adopt that timing as a preset.
