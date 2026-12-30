# JAX Studio · Five production gates

**School POV exception (EP10 V3 and EP11 V3).** The latest owner decision takes priority over the subscriber rules below. Show what prompts the action, give the partner a visible response and end on its consequence. Bullying is optional. Leave out all channel promotion, phone prompts and count reveals. Keep the acting, camera, sound and review gates. For a commissioned POV revision use `propose` with `--revision-of` and `--pov-treatment` and the original selection. The `school_pov` brief tracks setup, cue, reply, adjustment and payoff. Inspect both cuts around the fantasy and confirm that the return resolves the opening.

Use Python 3.10+, Git, GitHub CLI and OpenSSL 3 from the repository root. No background service or dashboard. `python studio/pipeline.py status` shows the next step. With no active commission, production is locked. The historical build.json alone cannot authorize a build. Run `python studio/check_pipeline.py` for offline tests. No tests publish or produce video.

State travels with [production.json](../production.json). Commit it with the corresponding source before a preview or master. Keep the two candidate summaries in English and present them to the owner in Vietnamese. Only include project-safe notes and decision references in this public repo. Keep transcripts, personal data, secret keys and private materials out of Git.

## 1 · Ideas — the only ordinary owner decision

On commission, compare earlier stories and unused possibilities. Offer exactly **two** distinct, carefully developed stories with a clear hook, timed beats, emotional response, earned reversal, ending, distinctive feature and production cost. Both hooks start with a rival pushing Jax at frame zero. Set each `logic.push_by` to the name in `logic.actors` with `acts: 1` and set Jax’s `seen` to 1. For a fresh pair, complete the [motive and cause review](../../.agents/skills/jax-studio/references/logic.md) in the `logic` field of each idea. Point to the timed evidence for each decision using one-based beat numbers. Review the actual story even when the fields pass validation. Then include `risk` (what viewers could misunderstand), `test` (cheapest observable proof) and `fallback` (simpler staging preserving the payoff) for each proposal. The CLI checks completion. Evaluate their substance with the [direction guide](../../.agents/skills/jax-studio/references/risk.md). Existing pairs and explicit second assignments retain their original records. Prefer quality over extra variants. Make a recommendation. Use the [input shape](ideas.example.json), replacing every sample value. IDs must be unused. Use a new version ID for a commissioned replacement such as ep99v2. Never overwrite an old cut.

```sh
python studio/pipeline.py propose EPISODE ideas.json
python studio/pipeline.py status
# STOP. Only after the owner explicitly selects 1 or 2 in the current conversation
python studio/pipeline.py ideas CHOICE --owner-approved --reference "Public-safe decision reference"
```

Replace uppercase placeholders throughout this guide. Use `propose EPISODE ideas.json --replace` if the owner requests another pair before choosing. Approval of the handoff or system itself never selects a story. The operator records the real chat decision. Software cannot authenticate chat text or judge originality by itself.

If the owner assigns **both** ideas in order, finish and archive the first episode before proposing the identical pair for the second ID with `--from-pair FIRST_ID`. This links both commissions and locks the first choice. Record the owner’s explicit second assignment with the normal ideas command. An unused idea alone never authorizes a production.

Every new submission needs `logic.bullying` for both ideas. Identify the target activity, intent, escalator, tactic, later beat, visible loss and responsive exchange. Use a registered rival as escalator. Quote the tactic verbatim from that beat and name the rival in it. The CLI catches missing evidence, chronology and normalized exact repeats within the pair or against previously chosen tactics on file. Compare older episodes and paraphrases manually. An old pair lacking this review stays archived. Write a fresh pair for a new commission. A written rewrite alone never opens a run.

## 2 · Prepare

Use the [brief example](../templates/original.example.json). Map each `interaction` point to a pair of shot name and local integer offset in that shot’s `contacts`. Stage zero contact, imbalance and landing in the first shot, followed by settle. Mark the deliberate sabotage after contact and the ordered cue, reply and adjustment. These can overlap the physical action. Cover the sabotage shot with BUG_049 and the reply shot with BUG_050. Include every mapped shot in `--critical`. The existing preview checks the samples against current evidence. The standalone compiler still reads historical briefs. The skill and production preflight enforce the new map.

Keep the compiler’s `cast_profile` value `jax20_ai1`. Use `jax20_mimi` and `jax20_ziggy` for the current cast. The old appearance IDs are historical. The new preview and master workers route shared helpers through the same AI1 cast. Search for `jax20_set` to load layouts without study movement. See the [library](../library/jax20/README.md).

Mark the first shot `bullying`. Include 0 in its local contacts. Apply [incident prevention and LIVE rules](../../.agents/skills/jax-studio/references/prevention.md). Bind `prevention` to existing incident IDs, named shots and concrete tests as in the [sample brief](../templates/original.example.json). Include all referenced shots, phone taps and each displayed LIVE role in `--critical`. Search catalog, usage, sets and known issues. Stage the set before movement and framing. Keep the approved premise verbatim in `studio/templates/EPISODE.brief.json`. Compile with [original.py](../templates/original.py) into an unused temporary directory. Put the metadata, named scenes, clock and adapter under episodes/ and the renderer under studio/. Keep draft usage and new asset declarations out of the catalog. Use the episode's actual shot names in place of OPENING and PAYOFF. Stage new renderer inputs in Git so the existing cache planner can see them.

```sh
python studio/pipeline.py prepare --critical OPENING PAYOFF --staging "Layout and contact notes" --reuse "What was searched and used"
```

Include the first shot and the essential beats. For older proposals add the risk, test and fallback to staging notes. Check camera paths through the proposed layout before costly detail. If a smaller first pass can settle the highest risk, compare the sample count with `python .agents/skills/jax-studio/scripts/review.py --brief PATH --focus SHOT_NAMES`. Cover all critical shots with matching evidence by the end of preview. The plan must use the 40-second cap, the rapid mouse action and a per-shot sound plan. Additional technical checks remain in [SCENES.md](../SCENES.md).

## 3 · Preview

For an authorized build only, set the matching episode in build.json, release false, mode preview, and a list of critical shots. Run `python studio/produce.py --check` before synchronizing the gated source to render/studio. A push there starts Actions. Inspect the review sheets at the actual critical moments. Check each prevention test and record observations by ID in the existing notes. Declared screen taps require projected fingertip measurements from the preview renderer. Aim for one or two rounds when useful. Group corrections and preview only affected shots. Natural overlap is fine if the action reads. Do not rerender geometry for a caption touching hair.

```sh
python studio/pipeline.py preview --runs RUN_ID --notes "BUG_040 OBSERVATION. BUG_048 PAYOFF. BUG_049 FALL_AND_SABOTAGE. BUG_050 EXCHANGE. OTHER_IDS_AND_FINDINGS"
```

Supply multiple run IDs separated by spaces to combine coverage. The CLI downloads verified-build from successful scene runs and checks frame coverage, source dependencies and shot identity. Old frames cannot cover a changed shot. No arbitrary preview quota.

## 4 · Finish and self-review

Add captions and comments as overlays in post where possible. Keep text that belongs on a phone in the shot. Make a fresh cue sheet, action effects and mix. Reuse the existing 0.82× lowered-pitch music, isolated vocal reactions and the fast mouse take. For each new effects cue except click_run, record `source_episode` equal to the current ID in audio.json. Check sources and listen for embedded background sound. Metadata alone cannot establish provenance.

Provide the adapter's mixer, checker and route tests. Set the matching master mode, keep release false and run preflight before the authorized build. Watch the cut and listen to the whole mix. Inspect contact and cut exceptions. Record both attestations only after doing the work. If either is missing, stay here.

```sh
python studio/pipeline.py finish --run RUN_ID --watched --listened --notes "Picture and sound findings. BUG_049 observed impact and harm. BUG_050 observed response and adjustment."
```

Replace all example findings with observed details. Watch the fall and exchange at normal speed. Record separate BUG_049 and BUG_050 findings. Keep the issues open until visually retested. The CLI reruns [postflight](../postflight.py) on the matching artifact. For a changed plan, picture or mix use `python studio/pipeline.py reopen STEP --reason "What changed"` to return to completed step 2, 3 or 4 before closing the run. This discards downstream passes. For a mix fix before finishing, simply rerun the authorized audio build. A changed camera requires fresh coverage. Keep critical shot declarations up to date.

## 5 · Archive only what was used

After review, add EPISODE.usage.json to episodes/ from the confirmed brief and register only new items that actually appear. Keep existing IDs and credits. Check `python studio/catalog.py check`. Retain the baseline Git commit locally for the library comparison. Use the verified pinned MP4 URL from an authorized delivery, without enabling automatic releases.

```sh
python studio/pipeline.py archive --url PINNED_GITHUB_MP4 --notes "Used techniques, issues and lessons"
```

The summary records shot usage, the delivery URL and master digest. Archive the episode report and update handoff metadata. The next commission can now start. Never commit private logs or a key.

## Permanent owner key

The owner keeps a private offline HTML file. Never request the file or a private key. Only the public verification key belongs here. A waiver is an explicit exception for one current step. For step 1 use `python studio/pipeline.py challenge --choice CHOICE`. For other steps use `python studio/pipeline.py challenge`. Show the exact challenge and reason to the owner. They paste it into their offline file, verify the episode and step, and return just the signature.

Append `--waiver SIGNATURE` to the corresponding step command. A waived choice needs the option number, preparation needs a compilable plan and critical shot names, and final review still requires a real master run. A waived preview or archive needs no run or URL. A waiver never certifies work as reviewed, grants publishing rights, replaces the build inputs or bypasses technical safety. The key has no expiration. Its signatures cannot transfer between episodes, steps, revised requests or different choices.

These are workflow controls for trusted operators. A writer who can replace the checker, keys or history can change the controls. Protect repository access accordingly. The production entry point checks the gate before starting a preview or master.

## Acting and camera evidence for new runs

The CLI marks every new proposal for these checks. Completed records keep their original rules. These minimums are studio defaults for detecting a repeat of EP09 V2. A numerical pass alone cannot establish believable acting.

1. **Ideas.** Identify whose attention changes, what the body does before the hand arrives, and why the camera follows. For an explicit same-script revision, export the completed proposal unchanged and use `propose NEW_ID FILE --revision-of OLD_ID`. The source must have an explicit selection, the same episode number and a lower version. Only its original choice can pass the new ideas step. Record the new commission. Keep `--from-pair` for the other idea.
2. **Prepare.** Include BUG_053 (rigid limbs), BUG_054 (body turn, weight and gaze) and BUG_055 (viewpoint and visibility) in prevention and critical coverage. Copy the structure of `performance` in the [EP09 V3 brief](../templates/ep09v3.brief.json). Supply traveler and partner rig codes and nonempty shot lists for walk, turn, pair and camera. Each needs two or more declared local contact samples. Place feet, hips, shoulders and props before designing the camera. A reach beyond a rigid arm calls for a step, lean or closer prop. Keep arm and leg lengths through sitting, pivots, contact and release.
3. **Preview.** Export `performance()` from the renderer after drawing a frame. Return camera yaw and elevation in degrees, maximum limb basis or link length error, measured bone count and a dictionary by actor with body yaw, world face yaw, root X, root Z and stride angle. Use the transforms actually submitted. See [the renderer](../episodes/ep09v3.py) and [gate tests](../performance.py). Exclude inserts from action witnesses. Inspect in motion at normal speed as well as on the sheet. Include separate, concrete BUG_053, BUG_054 and BUG_055 findings in notes at preview, finish and archive.
4. **Finish.** Preview samples and the full frame log must pass. Check rigid transforms to 0.001, a torso turn of at least 40 degrees, travel over 0.5 units with 18 degrees of leg swing, two reciprocal samples within 68 degrees for the body and 35 degrees for the face and a motivated camera change of at least 15 degrees within a shot. The camera may hold during a reaction. Check feet against the ground, lead and follow, hand contacts in depth, shoulder occlusion, scenery, pacing and expressions manually. Reject sideways skating, arm extension or a hidden response even when the measurements pass.
5. **Archive.** Retain the frame report, notes and contact evidence, link incident retests and preserve older cuts. Record remaining limits explicitly. Do not promote a studio review to owner acceptance.
