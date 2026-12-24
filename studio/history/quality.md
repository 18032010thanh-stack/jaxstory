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

## EP03

The [first sheet](ep03/before.jpg) shows the title overlap at 34 and face occlusion at 322. The [delivery sheet](ep03/review.jpg) has a revised route and timing. Check the title at frame 34, the red diamond on the carpet at 270 and the doorway at 567, then inspect frames 652 and 699 for the catch and return.

A malformed reaction index caused [the first sample](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51340072326) to fail during import. The EP03 workflow now compiles the episode scripts before installing dependencies. Use a chained syntax check before pushing any timeline edit.

The 80 loading frames start at 944. Verify the prompt during frames 981–1023, one uninterrupted click run and the reveal at 1024. The studio workflow compares both display calls through frame 1061 against the approved loading motion.

The [first street review](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51341840467) used a phone tap on the front door. The contact audit caught five events where the story contains four. Use a two-note doorbell at frames 414 and 420. Keep the phone-tap assertion at 201, 751, 777 and 876.

## Doorway continuity

In the [earlier route](ep03/previous_route.jpg), the guest reached the living room before the two rivals were shown moving. The revised [shot sheet](ep03/review.jpg) follows them out past the red carpet. Check the reaction, the crossing and the arrival together at 444, 490, 523, 567 and 590. Their positions are calculated from a common clock in `through_door`. The studio test checks travel between adjacent frames, clearance at the doorway and order of arrival. It samples actor origins. Inspect arms and props visually as well.

## EP03 V2

Build [empty views](ep03_v2/empty_sets.jpg) before blocking. Compare the [first animation pass](ep03_v2/first_pass.jpg) with the [final frames](ep03_v2/review.jpg). The phone request and head shake need different arm heights. Keep the door bouquets out of the bookcase reaction at frame 413. At frame 516 Ace's face should be visible between the raised phones.

At frame 550 the [first route check](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51354155948) measured a rival center at X = 3.226 during re-entry. The doorway check allows 3.04 for the character center. Start the lateral slide at 552, after both actors have passed the posts. [Route measurements](ep03_v2/routes.json) show crossings and peak displacement.

## EP05 V3 and EP06–07 production history

These are observations from archived cuts. Follow [current owner decisions](../../OWNER_DECISIONS.md) before any reuse.

* Keep the curb outside the traffic lane and the whole building beyond the sidewalk. Test the complete footprint, not just its center. A recorded action can land beside the prop. Use the same surface, facade and road markings on both scales.
* For a video-to-phone reveal, use one advancing clock. Render directly into the viewer's screen from the first payoff frame. Check the frames on both sides of the boundary. Keep the wrist attached. Natural overlap is fine when the action still reads. Do not spend a new build on harmless partial occlusion.
* A reaction is more useful when it changes the story. Show the actual content under the sharing action and make the press, confirmation and consequence readable.
* These cuts used the lower red CTA with the full click recording at 1.5× in 29 frames. They omitted the strip below the button and the colored result footer. Music speed was independent.
* Preview contacts, phone labels and key transitions before exporting. Confirm the receipt from the actual run, preserve the previous cut and distinguish studio review from owner approval.

## Small sets and gesture timing

Preview the actual imported palette and the end of each gesture. A pose can settle two frames before a cut even though the middle of the shot moves. Keep the performer's attention on the incoming prop until it lands. Use a full arm silhouette on either side of a facial reaction when that helps the joke. Review the lowest hand corner and the top of any pressed pad throughout contact.
