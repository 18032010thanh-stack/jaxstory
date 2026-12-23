# EP03 · When Jax Almost Hits 100 Subscribers

[Shot sheet](review.jpg) · [Audio cues](audio.json) · [Production timeline](../../episodes/ep03.json) · [First visual pass](before.jpg)

## Story decisions

The 26.47-second reference starts near the goal. Two rivals show their larger followings, a celebrity arrives, and the count flashes past 100 to a million. The new cut holds the first victory long enough to read and gives the guest a reason to share the channel. The 41.13-second version adds 14.66 seconds across the story.

| Time | Picture | Sound and purpose |
|---|---|---|
| 0.00–3.20 | The count climbs from 97 to 99. Jax fires a party popper and gets one limp streamer. | Three rising tones lead to a small puff. Save the full burst for the end. |
| 3.20–8.60 | Mimi shows 670 and Ziggy shows 6,700. Ziggy cancels a subscription. The board drops to 98. | Mocking laughter gives way to a single tap and a disappointed reaction. |
| 8.60–11.30 | Ace and Theo leave the 100M awards carpet and head down the street. | Footsteps stop as Jax starts to cry. |
| 11.30–14.37 | Ace sees Jax through the window and stops at the double doors. | A sob motivates the detour and a two-note bell signals his arrival. |
| 14.37–17.00 | Mimi and Ziggy turn and run from the party room out to the porch. | Footfalls continue over the reverse cut. |
| 17.00–19.70 | The rivals raise their phones and move aside. Ace walks through the doors. | The camera sound gives way to footsteps. |
| 19.70–22.77 | Light moves over the facets as the award slips. Jax catches it just above the floor. | Chimes, a gasp and a soft impact. |
| 22.77–27.87 | Jax hands back the trophy. Theo takes Jax to 99. Ace makes it 100. | Each tap has its own rising note. Hold the real milestone before the next surprise. |
| 27.87–31.47 | Ace shares Jax with his 100M followers. | Notifications accelerate after the share. |
| 31.47–35.40 | TV and phone load together. At 34.13 both cut straight to one million. | One continuous click recording at 99 percent. The reveal lands on the music drop. |
| 35.40–41.13 | The rivals react and bow. The popper finally fires at 38.93. | Bow accents lead into a full burst and laugh. |

## Reuse

Use `creator_awards`, `city_block`, `house_front` and `walk_with_award` to revisit the route. The guest and props are catalogued as `ace`, `diamond_award`, `creator_share` and `party_popper`. The relevant helpers are `hold_award`, `tap_creator_share` and `fire_party_popper`. The popper burst also needs the overlay in `render03.finish`. Keep the same camera or project the launch position again.

Music is a continuous excerpt of Royalty Funk by LXNGVX and Maestro Chives at 0.82× with pitch lowered. Effects and reactions use the EP01 library. There is no dialogue track.
