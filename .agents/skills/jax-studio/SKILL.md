---
name: jax-studio
description: "Plan, direct, produce, revise and review JAX STUDIO subscriber Shorts in 18032010thanh-stack/jaxstory. Use for Jax episode pitches, story comparisons, shot design, animation, sound, Actions previews, gated renders or delivery. Recognize requests like đề xuất kịch bản Jax, làm tập Jax, sửa EP and so lại các tập."
---

# JAX STUDIO

**School POV exception (EP10 V3 and EP11 V3).** The latest owner decision takes priority over the subscriber rules below. Show what prompts the action, give the partner a visible response and end on its consequence. Bullying is optional. Leave out all channel promotion, phone prompts and count reveals. Keep the acting, camera, sound and review gates.

Work from the trusted `studio/jax-series` checkout of [jaxstory](https://github.com/18032010thanh-stack/jaxstory/tree/studio/jax-series). This skill directs the existing studio. Its ZIP contains no engine, cast or soundtrack. Speak Vietnamese to the owner. Write repository materials and screen copy in English.

## Decide what is authorized

- Only for English episodes, consult the relevant owner decisions, handoff or series ledger as needed. Keep the usual production checks for actual changes.
- Takeover is already approved. Do not require a report or capability test. For Vietnamese Bến Mây use [CONTINUE.md](https://github.com/18032010thanh-stack/jaxstory/blob/viet/ben-may-assets/CONTINUE.md).
- For a comparison, status request, training or a skill update, stay out of production. Preserve pending proposals. For a request for ideas, stop after the pair. For one requested script rewrite, show that draft only and wait. Check rejected cuts and holds in series.json before using any historical review. For an approved production or revision, resume at the actual gate. An existing render request grants no authority.
- Resolve the skill directory as the folder containing this file. In examples `SKILL` is a shell variable set to that folder. Default in this repo is `SKILL=.agents/skills/jax-studio`. Run the helper only in a trusted checkout. It imports project Python.

## Look up JAX20 during preparation

Run `python studio/catalog.py find jax20` and consult `studio/library/jax20/README.md` in the studio checkout. For new stories import `actor` from `library.jax20`. The owner approved the five AI1 looks and original PNG outfits. Keep them for all new work, including AI2 and AI3 settings, inserts and phone poses. Use `jax20_mimi` and `jax20_ziggy` in the brief. Keep the compiled `jax20_ai1` profile. Retain Jax's original appearance. Use `library.jax20.sets.backdrop('S01')` through `S15` for static layouts. Reblock all acting and camera work. Never transfer owner approval from appearance to animation, study shots or rejected cuts. Use `father_new` for the father and `d` as a friend. Preserve the released cast in existing cuts. Check the first frame and the payoff separately. Check both heads and the point of contact, the entire depth of the set, and props occluding the action. Compare the rival, framing and impact timing with earlier openings. A catalog study does not authorize rendering or replace a gate.

## Direct a story before designing a shot

First apply [Character motives and causality](references/logic.md) to each candidate. Read the timed action forward without the ending. Rewrite unearned choices, unexplained meetings, impossible knowledge or missing reasons to subscribe before cost or technical risk. Read [Five films, five ways to change the outcome](references/direction.md) and [Risk and effort](references/risk.md) before pitching or revising. Spend effort on a readable loss, choice and consequence. Test the weakest inference before building detail. Run the read-only comparison from the project root.

```sh
python "$SKILL/scripts/review.py"
```

Apply [deliberate bullying and responsive acting](references/logic.md#deliberate-bullying-and-responsive-acting) before showing a rewrite or pitching. Read the actual EP02 fall and escalation, then compare recent openings. Identify Jax’s goal, deliberate sabotage after contact, humiliation, loss and an exchange in which each person changes what the other does. Reject a generic shove, rigid tilt or a reskinned incident. Preserve separate rival motives. Review BUG_049 and BUG_050 through the existing gates.

1. Compare **each** idea with all five cuts and recent approved stories. Find the closest precedent and explain which decision and consequence change. Give each idea a different reason for someone to support Jax. Use the new brief to decide which visual devices belong.
2. Apply the [six locked direction rules](references/logic.md#locked-direction-for-new-cuts-from-ep07-v2) at pitch, staging and review. Every new story opens with bullying. A rival physically pushes Jax at frame zero. Preserve functional sets, in-world communication, EP02 comparison screens, voluntary subscriptions and a visible payoff. Make the lost opportunity and Jax's hurt readable. Give the two rivals distinct actions. Family, discovery or a shared wish may drive the response after the incident.
3. Remove prop names and the final counter from the outline. Describe who causes the loss, who changes their mind, what they do and what the last image restores. If two pitches still tell the same story, rework one before submitting. If both rely on a clip going viral, try one route through a direct human decision. Never silently replace a submitted pair or an approved premise.
4. Record each new proposal’s `logic` with the actor cues and beat references in the example. Verify motives in the actual beats, including what each actor would do without the ending. Then include one specific risk, the cheapest visible test and a simpler fallback. Compare what the viewer gains against the work and uncertainty. For pending proposals keep the pair intact and address these points during staging.
5. Use the actual ledger format in `studio/automation/ideas.example.json`. For a fresh pair run `python "$SKILL/scripts/review.py" --ideas PATH` before submission. Read the quoted beats in context. A keyword match asks a question. Only the director can judge the answer.

## Make the film through the five existing gates

Read [Production and review](references/production.md) for the commands, contacts, mix, cost controls and delivery checks. Follow the live pipeline if its CLI changes.

1. **Ideas** — On commission, propose exactly two original concepts with timed beats, emotion, ending, difference, cost and a recommendation. Present in Vietnamese. Stop for a real choice.
2. **Prepare** — Record the explicit decision. Apply [incident prevention and mobile LIVE](references/prevention.md) to the brief. Block the set and entrances, search the library, plan the action, light, camera, sound and contacts. Compile the original brief. Check shot timing with `python "$SKILL/scripts/review.py" --brief PATH`. Use `--focus SHOT ...` for a smaller first pass when justified. Check risky camera paths against the set with `scripts/sightlines.py` before building. Provide real renderer, adapter and tests.
3. **Preview** — Review critical shots and adjacent cuts on free GitHub Actions. Compare before, contact and release. Batch visible fixes. Rerun affected shots only.
4. **Finish** — Verify the matched master with picture and sound. Listen through the full episode before attesting. Keep final review separate from owner acceptance.
5. **Archive** — Update the central incident register for newly observed failures and their retests. Register actual usage and sources. Verify requested delivery against the approved build digest. Return a pinned GitHub MP4 link when delivery is requested. Preserve earlier cuts.

Keep production status, unresolved issues and the next authorized action clear. Respect stops. Do not start a new episode on completion.

## Rigid movement and direction

Apply the [acting and camera requirements](../../../studio/automation/PIPELINE.md#acting-and-camera-evidence-for-new-runs) throughout the existing gates. Read BUG_053–055. For an owner-commissioned unchanged screenplay use the exact archived proposal with `--revision-of`, then record the new explicit approval. Keep every previous film intact. For a new story retain both pitches and the normal owner decision. Preview the body turn and footwork, eye lines, motivated changes of angle, joint lengths and prop clearance. Examine the moving sequence before accepting a contact. A passing technical report never replaces the acting review.
