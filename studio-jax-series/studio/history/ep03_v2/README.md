# EP03 V2 · When Jax Almost Hits 100 Subscribers

[Full shot sheet](review.jpg) · [Empty sets](empty_sets.jpg) · [Shot decisions](../../episodes/ep03v2.json) · [Audio cues](audio.json) · [Movement checks](routes.json)

## Layout

Use the same floor for every camera. The TV is at (0, 8.12, −4). The living room faces the wide, open red doors at Z = 13. Jax starts under the display. The rivals laugh from the bookcase side of the rug. The walkway is aligned with the door, so Ace can see the TV and Jax together. The camera can omit a wall behind the lens without moving a character. The award stage is a separate set.

| Time | Action | What to verify |
|---|---|---|
| 0.00–2.90 | The party popper fails at 99. | Music begins immediately. Three rising tones and a puff. |
| 2.90–8.17 | The view cuts to Mimi and Ziggy on the right. The green subscription button goes red and 99 becomes 98. | Compare the console, shelf and rug borders. |
| 8.17–10.33 | Ace and Theo face the press. A camera fires and the red trophy glints. | The metal, polished edges and crystal respond separately to the light. |
| 10.33–13.47 | Ace approaches the house and sees Jax crying. | The open door frames the same TV. |
| 13.47–17.00 | The rivals race out and hold up their phones. | Track both crossings in the high reverse shot. |
| 17.00–20.37 | Ace shakes his head, pushes them away and enters between the dropped phones. | Each phone has its own release, spin, impact and settling time. |
| 20.37–25.60 | Ace approaches Jax. Theo and Ace subscribe. | The two taps reach 99 and 100. |
| 25.60–30.93 | Jax jumps, Ace shares the channel and both screens load. | One continuous click recording from frame 885 through 927. |
| 30.93–38.67 | Both screens reveal a live counter. The rivals bow and the popper fires. | Subscribers continue climbing past a million. |

The render uses a single 0.82× pitch-lowered Royalty Funk excerpt from the first picture. The dialogue-free effects track includes camera shutters and two independent phone impacts.

## Build and reuse

The [workflow](../../../.github/workflows/jax-100-v2.yml) runs on the dedicated render branch. Use the [empty room pass](../../inspect_house.py) before blocking. The [calculated paths](../../episodes/ep03v2.py) and [clock](../../episodes/ep03v2_clock.py) drive the cameras and screens. See [CC0 surface credits](../../library/surfaces) for the downloaded materials.

Check the [first pass](first_pass.jpg) against the final sheet. Compare frames 413, 516 and 539. Test all world tracks and screen calls with [the route audit](../../check_routes_v2.py) on an EGL runner. Floor tracks describe actor centers. Review sleeve clearance and hand contacts separately.
