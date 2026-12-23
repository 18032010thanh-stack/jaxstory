# Production notes

| Episode | Symptom | Cause and correction | Regression check |
|---|---|---|---|
| EP01 | Face hidden at 34–35s | Body or leg in the sight line. Restage falls and keep camera on the open side. | Review ground contact and face together. |
| EP01 | White frame at 37s | Camera crossed the ceiling. Keep overhead views open or constrain camera. | Measure every raw frame before captions. Review minimum spread frame. |
| EP01 | Small disconnected tapping hand | A substitute hand broke rig scale. Use a shoulder pivot and the full arm mesh. | Inspect approach, contact, withdrawal, new count and button. |
| EP01 | Hair changed | Recolor and scale on Jax removed. | Compare original hair and wardrobe with approved EP01 assets. |
| EP01 | Uneven music | Segment changes and strong ducking. Reuse the approved single 0.82x continuous stem. | Align the drop to the reveal and audition the lead-in. |
| EP02 | Phone covers eyes or mouth | Full lift at 89 degrees brought the phone too high. Lower the raised wrist and reframe. | Check 211, 237, 474, 508, 597. |
| EP02 | Hand disappears behind phone | Pivot did not travel far enough along camera axis. Match the inside corner to the edge of the button. | Check 253, 258, 262, 551 and 571. |
| EP02 | Hook caption intersects gold goal | Separate board, hat, and title vertically. Fade title before the hit. | Check 0, 34, 65, 86 and 94. |

## EP02 review samples

First review [51193282126](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51193282126), second review [51193655795](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51193655795). The tap comparison shows the same contact phase, one frame apart. The portrait comparison uses frame 474 in both reviews.

| Before | After |
|---|---|
| ![Hand hidden, frame 257](reviews/tap_before.jpg) | ![Hand visible at the button, frame 258](reviews/tap_after.jpg) |
| ![Face hidden, frame 474](reviews/phone_before.jpg) | ![Lowered phone, frame 474](reviews/phone_after.jpg) |

## EP02 second cut

The first edit left the phone on Studio while the TV started at 19%. It also changed the prompt to a green confirmation and added a separate pop. Use a single progress variable and distinguish zero from an inactive display. The two friends' earlier subscription actions are independent of this reveal.

| Frame | Both displays | Sound or prompt |
|---|---|---|
| 580 | 0% | Start loading |
| 597 | 49% | Halfway through the animation |
| 614 | 99% | Hold |
| 617–659 | 99% | Red prompt and one continuous EP01 click recording |
| 660 | 1,000,000 | Direct reveal on the music drop |

Check the EP02 audio cue sheet with the studio self-test. Reject single-click substitutes, added pops during the hold and a second confirmation screen.

## Studio tooling

| Failure | Repair | Next check |
|---|---|---|
| [Preview engine could not load EGL](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51336389490) | Install libegl1, libegl-mesa0 and libgl1-mesa-dri in the preview job before importing the renderer. | Verify an actual headless draw. A successful Python install alone cannot prove EGL support. |
| [Pose round trip failed](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51336567693) | Normalize tuple channels to JSON lists before comparing the source with the stored sample. | Compare all samples at 30 fps during extraction and repeat selected source comparisons on studio changes. |
| [Striker cropped at the side of the initial motion sheet](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51336690470) | Center the preview camera on Ziggy without changing the world anchor shared with Jax. | [Rebuilt previews](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51336918243) include a [paired view](../library/motion/poses.jpg). |
