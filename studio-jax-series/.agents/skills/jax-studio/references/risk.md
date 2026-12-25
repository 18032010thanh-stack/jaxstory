# Spend effort where it changes what the viewer feels

## Before recommending an idea

Resolve [character logic](logic.md) before estimating risk or technical effort.

Use the same test on both pitches. In one sentence identify the loss, the viewer's question, the decisive act and its visible consequence. Hide the subscriber number and imagine the roughest readable set. What makes someone stay for the next shot? If the only answer is surface detail or a realistic effect, rewrite before proposing. Choose the strongest clear emotional change. When the benefit is similar, prefer the one with fewer unproven dependencies.

Write three short lines per idea, in the existing proposal. Share the tradeoff briefly in Vietnamese. Do the work yourself.

- **risk** — The one misunderstanding that would break this story. Include the hard dependency, such as an exact angle or a moving contact, in the existing cost note. Set count alone is a poor cost estimate.
- **test** — State the cheapest observation that would settle the risk and what success looks like on a phone. Use existing evidence, coordinates or a verbal sequence first. Do not render an unselected pitch.
- **fallback** — Name a simpler way to preserve this exact decision and emotional payoff. Remove a distracting transition, hold a readable wide, simplify a secondary prop or reposition a spectator. A premise change requires the owner.

For a pair already on record, capture these points in the existing preparation notes. Preserve its proposal and choice. No extra owner gate.

## After selection, before expensive work

1. Read the opening incident, reaction, deciding act and consequence in order. Describe only evidence actually visible on screen. Test the weakest inference. Who sees what and why do they react now? When a visual trick is essential, show the trick from the character's eye and the proof from a different view. Preserve a landmark. If the observer cannot link both views, change the staging before adding detail.
2. Check asset availability and rights, shared geometry, eye paths, contacts, source audio length and the short list of changed shots. Commit to the simplest viable plan. A reused room with a normal face reaction rarely needs a separate study. Keep new custom work to what changes the read. Stop adding detail once the action works at phone size.
3. For a moving lens near scenery, import `scripts/sightlines.py` in the working layout check. Feed the same camera function and placements used for rendering. Include the entire path, especially start, end and cut frames. Supply world-space eyes via engine camera parameters, named targets for faces, hands and screen corners, and approximate bounds for nearby obstacles. Recheck every affected path together after a change. For example, with the skill scripts folder on the Python path:

```python
from sightlines import check

# Replace these illustrative anchors with the production layout.
boxes = {"awning": ((-3, 3.5, 10.5), (3, 4.5, 12))}
samples = ((f, dict(at=(0, 4, 7), width=2+f/30, lens=.5),
            {"eyes": (0, 4, 7), "hand": (.6, 3, 7)}) for f in range(30))
hits = list(check(samples, boxes))
print(hits[:3], len(hits))
```

These are conservative segment tests on declared boxes only. Check possible false alarms against geometry. The test cannot detect an omitted obstacle, read an expression, judge artistic appeal or certify the frame. Retain visual checks. Share camera parameters with the episode code to avoid a second drifting path. See `scripts/test_sightlines.py` for historical regressions.

## Keep the existing preview gate efficient

- At preparation declare every critical shot honestly. For a risky story compare candidate preview scopes using `review.py --brief PATH --focus OPENING REACTION DECISION PROOF`. Use real shot names. Start with a small group that can falsify the story **only if** it can prevent a costly mistake. Otherwise combine the first review in a single pass. An early group can be a subset of the declared shots. Include risk at the entry and exit of the effect. Three attractive isolated images cannot establish narrative clarity.
- Use the existing authorization and Actions route. Review the evidence as a silent sequence before reading the captions. For timing-dependent action inspect movement around both contacts, not just isolated poses. A sample count covers the default sheet only. Review the needed adjacent images on Actions. Check sound against the final picture. Group necessary fixes by shared cause.
- If the same failure persists after a correction, change the setup using the fallback. Before any additional run identify the unresolved visible issue and what will differ. Do not spend another pass on an invisible detail. Never remove an essential contact, reaction, safety check or requested quality to meet a pass target.
- Check `pipeline.visual` and `scene_build.plan_for` before assuming a local change is isolated. A shared renderer or set edit can invalidate all shots. Lock the layout early, prefer shot-local camera overrides for isolated fixes where supported, and combine only verified runs with current matching keys. Cover every declared critical shot before closing preview. Hold the master if the viewer still needs an explanation.
- Use `studio/history/production.py` for actual milestones when measuring turnaround. Keep pre-render work, queue, review pauses, Actions wall time and delivery separate. Use observed scope and past runs to explain uncertainty. Never guarantee token or time savings from a smaller contact sheet.

## EP06 V2 retrospective

[EP05 V1](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51408105389) got value from the change of scale and Jax turning mockery into a casting decision. More architectural detail would have done little for that decision. EP06 was priced as one plaza. Its payoff also needed an eye-specific projection, shoe continuity, a plausible reaction and the audience understanding that the same pavement was flat. These should have been treated as the main risks. Keep the approved cuts unchanged.

The following figures sum GitHub Actions scene workflow durations from creation to update, including setup. They exclude time between runs and any unrelated workflows.

| Cut | Test and preview runs | Final run | Total workflow time |
|---|---|---|---|
| EP05 V1 | 5 runs, 201 s | 191 s | 392 s |
| EP06 V2 | 4 optical runs, 94 s and 3 previews, 137 s | 177 s | 408 s |

Sources in the [scene workflow](https://github.com/18032010thanh-stack/jaxstory/actions/workflows/scenes.yml). EP05 V1 runs 51406282801, 51406650026, 51407046461, 51407443800, 51407851149 and 51408105389. EP06 V2 optical runs 51673938405, 51674136764, 51674299239 and 51674413794. Compare the [first](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51675923432), [second](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51676176443) and [third](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51676381755) sheets at frame 425, followed by [the master](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51676562871). The first optical run through the final workflow spans 21 min 46 s. Gaps include unknown work or waiting. No token measurements are available.

All three later preview passes sampled 128 pictures across 26 shots. Each of the two revisions changed every shot key. The four optical runs tested just frames 682, 709 and 736. They missed the awning and tree at frame 425. A candidate first group of nine shots covers 51 samples including that camera path, hurt, repeated shoe, illusion, panic and flat-ground proof. It cannot replace final coverage. The original EP06 V1 separately had a failed master attempt followed by a change to the music tail. Check for intended silence before submitting.

## Superseded pitch examples for risk analysis only

**Domino chain.** The audience must see the gap and understand what transfers the push. Check a still wide for the gap and direction, then verify the last tile touches the car before the car moves, the car coasts and strikes the next tile before it falls. If it is hard to follow, clear the background and align both impacts in profile. Spend time on the silence during the crossing, not a complex simulation. The story still needs a visible reason someone supports Jax.

**Photo booth.** The viewer must link the star on the collar to Ben's poster and recognize the deliberate reversal of the closed curtain. Compare the two tag views at phone size, then read the first and last photo strips side by side. If the dog animation distracts, simplify secondary gags around a clear head tilt while preserving the agreed reunion. Check the handling of the dog and the curtain. A new animal rig and several close contacts are separate risks.
