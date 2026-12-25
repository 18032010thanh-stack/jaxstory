# Check motives before technical risk

Run this editorial pass on each idea before recommending it, and again after a substantive revision. It is part of the ideas step. The owner still chooses once. Start with who wants what. Establish cause, then emotion, then suspense. Estimate staging and cost only after the actions make sense.

## Read forward once without the ending

1. **Presence.** Where is each person normally headed, and why now? Show the shared setting or route in the opening action. Explain access to a screen, audience, prop or room. A school location alone cannot explain a private invitation.
2. **Purpose.** Give each active person a concrete goal independent of the desired final image. What would they do if the channel gained zero subscribers?
3. **Relationship.** Distinguish shared space, deliberate intrusion and voluntary collaboration. Jax has reason to distrust his bullies. A joint project needs prior evidence of changed trust, an obligation or another credible incentive. Keep each rival's action distinct.
4. **Knowledge.** Track what each person can see, hear or learn at that moment. Trace information from the event to the witness to their action. A viewer may see a secret that Jax cannot. Carry the same rule across cuts.
5. **Emotion.** Track the face or gesture linking a trigger to a decision. For an exit, sudden kindness, change of allegiance or new confidence, identify what changed for that person.
6. **Consequence.** For each turn say what the previous action made possible. Remove coincidences, conveniently placed cameras and unexplained audiences. Verify position, possession, time and who controls each device.
7. **Subscription.** Who can discover the channel, what did they experience, and what would they return for? Show a first motivated tap. Separate later series growth from the immediate local audience with a visible time cue where needed.
8. **Counterfactual.** Hide the count, ending and notes. Would the same person still make that choice? If an action exists only to reach a planned ending, rewrite the action or the ending before pitching. If a motive lives only in a note, move its visible evidence into a timed beat.

## Record only what matters

Use the example shape in `studio/automation/ideas.example.json`. Each `logic.actors` entry names a decision maker. Cover Jax, each participating rival and any decisive helper. Describe `presence`, `goal`, the visible `cue` and resulting `response`. Use one-based beat numbers `seen` and `acts` for the decisive moment. A same-beat response needs a visibly earlier cue within that beat. Add `relationship`, `cause`, `subscription` and `without_ending` to the logic summary. The timed beats must tell the story unaided.

Read the worksheet in order. The CLI checks required evidence, beat references and chronology. Human editorial judgment must catch implausible motives even in a fully populated form. If a missing reason is a creative gap, solve it in the draft. Do not ask the owner to fix it. Preserve submitted and approved history. Existing assignments stay subject to the same editorial review without rewriting earlier records.

## Regression cases from discarded pitches

- **Autograph queue.** A mother came to support her son. Mockery aimed at him gives her a reason to comfort him. Having her walk out simply to set up a chase contradicts her original intent without a new cue. Also establish why a novice has access to an event. Reject the unexplained departure even if a form mentions embarrassment.
- **Cup challenge.** Two classmates can encounter Jax at school. That tells us nothing about why he would trust them to run a blindfolded broadcast. Reject the partnership without prior evidence. Uninvited rivals interfering with something he already does alone have a different, observable route into the action.

## Deliberate bullying and responsive acting

- **Read the source.** In [EP02’s clock](../../../../studio/episodes/ep02.json) Ziggy knocks Jax down at frame 94, both rivals boast at 162 and Ziggy unsubscribes at 258. The eight at 279 takes him farther from ten. In [the performance](../../../../studio/episodes/ep02.py) the arm drives through, Jax loses height, throws his arms out, lands seated and loses his hat. His face changes with the impact. Retain today's frame-zero contact rule. Borrow the causal structure without copying the timing, hat or unsubscribe gag.
- **Design the insult.** What is Jax trying to protect in the first image? How do the rivals know? Why target him now? Give each a different action and let one act on the other's cue. After the shove, show a deliberate escalation and its cost. Let them see the damage and mock what matters to him. When status is the weapon, show the EP02 dashboard and Jax’s reaction. If the location and prop can be swapped with yesterday’s episode without changing the attack, rewrite it.
- **Direct the fall.** Read the force from the hand through the shoulder to the supporting foot in one angle. Show a failed step, bent knees, protective hands, landing on a surface and weight settling before recovery. Track whatever Jax is carrying. Avoid sliding the root, tilting a rigid torso and springing upright. Compare [the rejected S01 staging](../../../../studio/library/jax20/AI1/S01/scene.py) and [the repeated push](../../../../studio/library/jax20/AI2/common/core.py) only for diagnosis.
- **Direct a conversation.** Even without words, one person offers a cue. The other looks, understands, hesitates and answers. The first then changes their action. Let gaze lead the hand, allow overlap motivated by interruption and show release. Avoid synchronized nods, alternating poses and pantomime that explains the plot to the viewer. Play the exchange muted at normal speed. Who saw what, and which action changed?
- **Reject early.** Name the loss without the count. Hide the notes and check if the next decision follows from it. Compare the method, response and reversal with EP01–05 and recent approved cuts. A shared asset can stay if the conflict and performance change. Check contact samples during preview and judge the continuous action in the actual cut before signing off. Keep these checks within the five gates.

For new cards include `logic.bullying` from the [example](../../../../studio/automation/ideas.example.json). Use a named rival and quote the concrete follow-up action from the cited later beat. Cover visible mockery in that sequence. An exact-text duplicate check cannot detect the same plot paraphrased. Review it yourself.

## Locked direction for new cuts from EP07 V2

1. **Physical bullying.** Open every new episode with a rival physically pushing Jax at frame zero. In both pitches name the pusher in `logic.push_by`. Record the rival acting and Jax seeing the cue in beat one. Show the shove in the hook and timed action. Stage a visible push, a loss of balance and recovery, then the social consequence. A prop obstruction alone is insufficient. Keep separate objectives for both rivals. Check the actual contact frame and the reaction in sequence.
2. **Functional sets first.** Walk the action from the character's position before choosing a camera. A lunch seat needs a reachable table and a route in. Preserve furniture, sightlines, ownership and object states across cuts. Move the camera to solve occlusion. Partial overlap is fine if the cause and effect read.
3. **Evidence inside the scene.** Let viewers discover what the character sees. For a message show sender, send, alert, gaze, readable recipient screen and response in order. Apply [mobile LIVE checks](prevention.md) to the appropriate role. Give live chat a real avatar, name, text, input and status within the phone or broadcast. Avoid explanatory subtitles. Block the path of the lens against heads and forearms.
4. **Subscriber comparison.** Use EP02's Studio dashboard for every boast and comparison, including zero. Follow studio/episodes/ep02.py and library.actions.raise_phone with mode='stats', which calls jax_donut/art.py screen. Preview at phone size. Separate this from live chat, subscription controls and the result screen.
5. **Voluntary support.** Show value, then a viewer choosing to subscribe. Preserve the lower pointer, rings and fast click run. Keep the host engaged in the activity. Place the reveal on a motivated display. Avoid having Jax interrupt an activity to hold up a call to action.
6. **Visible consequence.** Hide the digits and check that the final image still shows how the original loss was reversed at a convincing scale. Show who changes the environment, how and why. Check an intermediate state before the wide reveal.

For the lunch revision only, keep every food item on the tilted tray, pull the chair away, let Ben clink his can against the live screen and have pupils join tables. Future stories need their own actions.
