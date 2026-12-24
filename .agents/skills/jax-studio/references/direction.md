# Five films, five ways to change the outcome

Read this before outlining. Frame numbers start at zero, at 30 fps. Times and cues are evidence from particular cuts. Keep new stories original. No external reference video is required.

## What the audience is waiting for

| Cut | Question raised by the loss | Decisive action | Image that answers the question |
|---|---|---|---|
| EP01 · Giant Donut · 38.93 s | Will anyone care about a channel with zero subscribers? | Family members choose Jax while the number is tiny. | He enjoys the meal again. The donut grows. Back at school the two classmates bow in turn. |
| EP02 V2 · 24.77 s | Can he get the one missing subscriber when someone can even take one away? | Two friends each restore one visible step. | Ten is achieved before the spectacular count. The party hat returns. |
| EP03 V2.1 · 38.67 s | Which person will the visiting star notice? | Ace sees Jax, refuses the rivals' appeal and walks past them. Theo and Ace subscribe. | The failed party popper finally works. |
| EP04 V3.1 · 37 s | Can the boy they barred earn admission on his own terms? | Jax keeps trying. Viewers respond to his failures independently of the two hecklers. | The same person who closed the gate reopens it and steps aside. |
| EP05 V1 · 37.2 s | Who controls the story after the set is wrecked? | Jax watches the footage and deliberately directs a new ending. | The hecklers ask for roles. Jax calls the next take. |

## How each cut earns that answer

### EP01 · Private support before public vindication

In the opening shot the hit, release and tumbling phone share one view. The rivals show 67 and 670. Hold on the tears. Frames 213–757 leave the class for the family table. Compare Jax's face at roughly 9, 12 and 18 seconds. His mood lifts before the donut grows at 611. The classroom returns at 758. The alternating bows give two characters different timing in the same composition.

**Use the lesson** — Show the first supporter caring while success looks unlikely. Let the smallest number matter. Do not make a relative appear simply to solve the finale.

Evidence in `jax_donut/story.py` (`opening`, `classshot`, `home`, `apology`), `jax_donut/full.py` and `studio/episodes/ep01.json`. Picture check against `Jax-Donut-v3.mp4` at `a7e695e6`. The approved audio master has a separate filename in the manifest.

### EP02 V2 · Let the audience count the loss

Nine rising cues reach frame 63. Interrupt the expected tenth with the strike at 94. The cancellation at 258 leaves eight by 279. Theo at 551 and Ben at 571 each supply exactly one. Keep finger, button, displayed value and face in legible order. The last hat beat at 710 links the ending to the interrupted party. The short running time works because the audience can do the arithmetic.

**Use the lesson** — Find a simple expectation the viewer can predict and interrupt. Before adding spectacle, stage the precise act that restores it. Preserve the distinction between the small story goal and subsequent growth.

Evidence in `studio/episodes/ep02.json`, `studio/history/ep02_v2/review.jpg` and `audio.json` in the same directory. The upper prompt, historical audio offset and static million belong to that release.

### EP03 V2.1 · Make a choice legible across rooms

At 27 the count reaches 99. The popper fails and a cancellation at 181 takes it back to 98. The press line at 245 gives the guests a reason to be nearby. Open doors put Jax in Ace's sightline at 352. The rivals run to the guest at 429. He refuses at 510 and crosses the threshold. Theo and Ace restore 99 and 100 at 722 and 752. The share at 816 follows a choice we have already seen. The popper works at 1104.

**Use the lesson** — Establish who can see whom and what they know. Hold on a choice between two people. A helper needs a path, motive and consequence. Compare EP02, where the arithmetic itself carries the suspense.

Evidence in `studio/episodes/ep03v2.json`, `studio/episodes/ep03v2_clock.py`, `studio/library/home.py`, `README.md` and `studio/SCENES.md`. The V2 board documents blocking. V2.1 restores the lower prompt, visible at 29.9 s in the selected cut.

### EP04 V3.1 · Two audiences, two motives

Mimi hits the button and blocks a creator with zero subscribers. Show the rule, the hurt at 118 and the effort to recover. At 218, 329 and 455, sourness, cold and pressure produce three different physical reactions. A split view lets the pair mimic, look at one another and duck. They laugh at 601. Other viewers respond at 650. At 716 the next day brings back the same barrier. Jax reaches the threshold at 928. The gate opens at 999. Confidence comes last.

**Use the lesson** — A repeated test needs a new physical consequence and an evolving reaction. Show why anyone would subscribe. Give the person who imposed the rule a visible choice at the end. Mockery alone cannot explain a helpful share.

Evidence in `studio/episodes/ep04.md`, `studio/episodes/ep04_clock.py` and `studio/history/ep04_v31/`. Compare the sound cues for the button, falling bar and gasp against the later sigh and breath.

### EP05 V1 · Change the meaning of a shot

At street level, vehicles, horn and scale sell a city. Frame 58 exposes the model. The tower grab at 101 leaves ruins at 216. A running camera at 253 and playback at 292 give Jax an idea. He rebuilds, sets the tank and directs a premiere at 535. The paper projectile gives the giant a clown nose at 693. Viewers respond at 731 and 782. A request to join at 953 turns the intruders into cast members. The slate at 1086 returns control to Jax.

**Use the lesson** — Return to a familiar image with a different author or meaning. Protect scale and light between views. Reserve the film-within-a-film structure for a premise where authorship matters.

Use `studio/history/ep05_v1/{README.md,timing.json,audio.json}` and the [V1 clock](https://github.com/18032010thanh-stack/jaxstory/blob/6777ea27a8e30ed229b4ea6a0915b2edea7a84a3/studio/episodes/ep05_clock.py). The current `studio/episodes/ep05.py` is the historical V3 implementation. Keep the selected V1 intact.

## Vary the timing and sound with the dramatic question

| Cut | Load begins | Count appears | Time left from the reveal | Reason to stay |
|---|---:|---:|---:|---|
| EP01 | 845 | 928 | 8.00 s | Let both former mockers respond to the boy they hurt. |
| EP02 V2 | 580 | 660 | 2.77 s | The arithmetic is settled. Return the hat and leave. |
| EP03 V2.1 | 848 | 928 | 7.73 s | Give the visitors, rivals and failed celebration a last beat. |
| EP04 V3.1 | 848 | 928 | 6.07 s | Someone must actually lift the barrier and let Jax through. |
| EP05 V1 | 828 | 908 | 6.93 s | The intruders now want to join. Let Jax decide what role they get. |

The same reveal frame in EP01, EP03 and EP04 is a historical edit choice. Work backwards from the last necessary gesture. A story can finish in 25 seconds. Before reusing a cue, check the opening sound records. EP02 builds expectation with nine dings, EP03 answers a rising count with a failed puff, EP04 ties a tap to a barrier impact, EP05 uses traffic to sell scale. A shared musical bed leaves room for four distinct openings.

## Compare the proposals

For each draft, answer these in a short working note. Put the important distinction in its existing `difference` field. Use the three risk fields on fresh proposals. No additional approval is needed.

| Compare against | Question for both ideas |
|---|---|
| EP01 | What specific gesture changes Jax's feelings before the big number? |
| EP02 | What can the viewer predict, then see go wrong? Who repairs it? |
| EP03 | How does the decisive person know what happened? Can we trace the path? |
| EP04 | Why would the supporter care? Does the last action answer the first insult? |
| EP05 | If we remove the recording or the crowd montage, what changes in the plot? |

Compare recent cuts too. EP06 V2 uses another damaged creation, a new use for the damage and an audience. Its decisive visual proof is the bird crossing flat pavement, followed by a hand test. The older ledger still mentions jaws. Use `studio/history/ep06_v2/README.md` for the delivered change. Reuse a camera axis, material or hand pose freely when appropriate. Test for repetition in the **sequence of decisions**.

**Worked comparison of the pending EP07 pair, without changing it.** In the domino story a moving deadline ends when the car hits the next tile. A replay can be removed without changing that rescue. The written “replays draw viewers” still needs a reason for a particular viewer to care. In the booth story a posted image lets Ben recognize the star tag. Removing that image breaks the search. Opening the curtain for Jax answers the exclusion. If the owner selects this story, check that the reason Ben finds the dog and the reason someone subscribes are both legible. They are different questions.

A good pair can share a phone or a location. Try to describe each reversal in one sentence without naming a prop. If both reduce to “they destroy his work, he films a better version, strangers watch and the rivals line up”, change the decisive choice in one. Avoid rotating mechanically through old plots or combining all five devices. Preserve the owner's selected story.
