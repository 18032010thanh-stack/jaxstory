# JAX STUDIO production and review

Use the trusted `studio/jax-series` checkout. Read `studio/automation/PIPELINE.md`, `studio/SCENES.md` and the current ledger before operating it. Commands below are examples at separate decision points. Replace uppercase placeholders. Never run the whole page as a script. Keep private chats, credentials, private signing files and source uploads outside Git.

## 1 · Ideas

```sh
python studio/pipeline.py status
python "$SKILL/scripts/review.py" --ideas PAIR.json
python studio/pipeline.py propose EPISODE PAIR.json
```

For a new commission use an unused episode ID, including a fresh version ID for a commissioned replacement. Each English proposal needs title, hook, premise, duration in seconds, at least three timed beats, ending, difference and production cost. Complete [the story logic review](logic.md) and record `logic` first. Include `risk`, `test` and `fallback` on each new idea as described in [Risk and effort](risk.md), plus `recommend` and `why` on the pair. Present in Vietnamese and wait. Use `--replace` only for a requested new pair before selection. If the owner assigns both in order, follow the ledger's `--from-pair` procedure after the first archive.

After the owner chooses the exact displayed story, record the decision using a short public-safe reference.

```sh
python studio/pipeline.py ideas CHOICE --owner-approved --reference "DECISION"
```

Follow any narrower stop such as a request for three frames only. Never infer a choice from a recommendation, a takeover approval or a technical pass.

## 2 · Prepare

- Preserve the selected premise verbatim. Use `studio/templates/original.example.json` as a schema. Document later explicit changes to the premise or visual treatment with the episode. If the brief and ledger disagree, resolve which direction the owner approved before producing it.
- Keep 1080 × 1920, 30 fps, 44.1 kHz audio, no spoken dialogue and at most 1,200 frames. End when the action resolves. Keep Jax's original blond hair and blue outfit, Mimi's red cap and green hoodie, Ziggy's pink hair, glasses and yellow hoodie. Follow the cast IDs, faces and proportions in `studio/series.json`. Give guests real entrances.
- Search `studio/LIBRARY.md`, `studio/library/motion`, shot usage, existing set code, `studio/history/quality.md` and `studio/history/incidents`. For example, run `python studio/catalog.py find phone`, `python studio/catalog.py uses sofa` and `python studio/catalog.py resolve scene_ep04_sour_face`. Compare assets by function across episodes. Keep placement, license, IDs and credits. For a needed wide environment or detail, find a free licensed asset first. Use configured secrets only inside authorized workflows. Never reveal a token or incur a charge.
- Plan a compact set with floor, exits, sightlines, prop anchors, lighting direction and contrast. Map each actor's path and target. Keep one shared transform for paired actions. Use shoulder-connected arms and show approach, touch, load, release and reaction. Preserve a natural bounce for laughter, a step or impact. Let the body settle. Reserve a confident smirk for an earned win.
- Pick frames after blocking. Hold the cause and result together when possible. Favor a still view or short push. Use a low angle or a wider reveal to change what the audience learns. Keep the horizon and geography stable. Verify lit screens, hands, gaze, scale, shadow and the state of anything dropped, damaged or restored.
- For every named shot define action, camera, sound, set, duration, assets and local contact offsets. Use `bullying` first and include 0 in its contacts. Apply [incident prevention](prevention.md) before compiling. Include the referenced shots in the critical list. Specify one `loading` immediately before `reveal`. Start a new count each story. Show 0–99% loading, then the lower cursor, prompt and rings with one intact 1.5× click run over 29 frames. Cut directly to the rising count. Keep multiple displays synchronized. Continue past 1M without stopping or resetting. Earlier layouts, counts and click lengths stay historical.

```sh
python "$SKILL/scripts/review.py" --brief studio/templates/EPISODE.brief.json
python studio/templates/original.py studio/templates/EPISODE.brief.json --out out/UNUSED
```

The compiler writes a draft. Implement the adapter, matching metadata, clock and named scenes under `studio/episodes/`, plus renderer, mixer, technical and route tests in `studio/`. Declare all set dependencies. Stage actual new inputs so the cache sees them. Hold catalog declarations and usage until archive. Select the opening and essential reaction, contacts and payoff by real shot names.

```sh
python studio/pipeline.py prepare --critical OPENING REACTION PAYOFF --staging "LAYOUT" --reuse "SEARCH_AND_RESULTS"
```

## 3 · Preview

For an authorized preview set `studio/build.json` to the correct spec, named shots, mode `preview` and `release: false`. Run `python studio/produce.py --check`. Inspect the diff and current gate. Commit the matching source and ledger. Only then sync to the persistent `render/studio` branch as described in `studio/SCENES.md`. Every push there starts a build. Never push an old request. Run rendering, analysis, mixing and encoding on free GitHub Actions only. Keep n8n optional and read-only.

Review the actual frames before, at and after each new physical contact plus both sides of each affected cut. Compare poses and scale at playback speed. Check whether the harm, pause, reversal and ending read with sound off. Verify that a hand lands before the object moves. Route tests cannot judge a silhouette. Accept harmless overlap. Group corrections and request only affected shots. Record evidence from successful matching runs. In preview notes describe the observed result for each prevention ID, including the mobile role, touch and release where applicable.

```sh
python studio/pipeline.py preview --runs RUN_ID --notes "BUG_040 FINDING. BUG_048 PAYOFF. BUG_049 FALL_AND_SABOTAGE. BUG_050 EXCHANGE. OTHER_IDS_AND_FIXES"
```

## 4 · Finish

Write a fresh cue sheet from the current performances. For each cue specify frame, visible cause, asset, pan, level and space for the next reaction. Start a single uninterrupted lowered-pitch 0.82× bed at frame zero only from the existing authorized user library. Never fetch protected music externally. If the approved stem is missing, request library access and keep the mix pending. Reposition isolated, authorized reactions and the intact mouse take. Create fresh action effects for this story. Use Sound for new audio by default. Omit unavailable generated audio and flag it. Check source rights, embedded music, clicks, clipping and timing. Do not recycle a previous effects sequence, reveal/bell pairing or complete mix. For each new effects cue except `click_run`, set `source_episode` to the current ID in `audio.json`.

Use `auto` or the applicable selective build mode, with release disabled. Review all six locked direction rules from logic.md. Inspect the actual readable device screen, send and receipt order, physical contact and final scale with sound muted. Verify the active spec and preflight before another authorized Actions push. Reuse verified streams within the same episode. If completed work changes, use `python studio/pipeline.py reopen STEP --reason "CHANGE"` as documented. Refresh changed dependencies and preview coverage.

Watch the finished picture and listen to the full mix with it. Inspect the Actions verification report for frame continuity, full decode, audio, duration, contacts and digest. Only after both real reviews run the following command.

```sh
python studio/pipeline.py finish --run RUN_ID --watched --listened --notes "Picture and sound findings. BUG_049 observed impact and harm. BUG_050 observed response and adjustment."
```

## 5 · Archive and deliver

Register only items actually used, including credits and `studio/episodes/EPISODE.usage.json`. Preserve the baseline Git commit. Run `python studio/catalog.py check`. For a requested delivery use a separate pinned GitHub MP4 commit and verify its bytes against the reviewed master digest. Keep release disabled. If delivery is unauthorized, leave that action pending.

```sh
python studio/pipeline.py archive --url PINNED_GITHUB_MP4 --notes "ACTUAL_USE_AND_LESSONS"
python studio/pipeline.py status
```

Update the report and handoff with the cut, changes, evidence and pending owner decision. Give the owner the verified direct GitHub download. Do not publish to YouTube or a third party without an explicit request.

## Exceptions

Only when the owner requests a skipped step, use `python studio/pipeline.py challenge` (add `--choice CHOICE` for step 1). Show the exact challenge and reason. The owner signs offline and returns only the signature for `--waiver`. Never request, replace or export their private file. A signature applies to that request and step only. It cannot certify a review, bypass technical checks or authorize publication.
