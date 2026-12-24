# Scene production

Use the [EP05 timeline](episodes/ep05.scenes.json), [EP04 timeline](episodes/ep04.scenes.json), [asset and shot index](LIBRARY.md), [measured costs](history/SCENE_RUNS.md) and [build request](build.json). GitHub Actions performs all rendering, mixing, encoding and decoding. Keep the EP01–04 approvals and delivery URLs unchanged.

Read [current owner decisions](../OWNER_DECISIONS.md) before production. Follow [the five production gates](automation/PIPELINE.md). These technical operations require the matching stage. Keep draft usage outside episodes/ until archival.

## Start an original story

Start with a visible discovery, wish or setback and a payoff the audience can understand without dialogue. A family member may start the action. Give Jax a meaningful response. Establish the set before moving the actors. Write a separate sound plan. Choose a goal only when needed. The [example](templates/original.example.json) uses a dummy EP99 ID for testing.

```sh
python studio/templates/original.py studio/templates/original.example.json --out out/draft
python studio/check_original.py
```

Use an unused output directory. The compiler writes a draft plan, shot cues, metadata, named scenes, usage declarations and a clock. Use `hook` for a general opening, including family stories, and `bullying` for an actual bullying incident. The compiler checks the opening beat, per-shot action, camera and sound, local contact offsets, 30 fps and the 1,200-frame cap. It reserves 29 click frames immediately before the reveal. Historical briefs may explicitly request 43. The last batch used the full recording at 1.5x with rapid=True. Keep the mouse action and check the current visual direction first. Supply the actual count progression and verify the visible 0–99% load, lower prompt, continuous clicks and rising count through one million in the episode adapter and checks. The draft leaves build.json alone.

Declare each set in the scene file, for example `"sets": {"plaza": ["studio/library/surfaces/"], "hall": []}`. A directory ends in a slash. List tracked art under every set that depends on it. A new set name still needs actual geometry, lighting, camera and routes. When uncertain, leave artwork unscoped so all shots refresh. Empty lists are valid. New goals use a fitted number plaque in library.party_room.goal. The original 10 and 100 keep their balloon layout.

Move the episode files into episodes/ only when the adapter, checks and assets are ready. Review the [library workflow](LIBRARY.md). Switch build.json to the new spec in preview mode with release disabled. Never push the previous episode as a placeholder.

## Make an edit

1. Work from the current studio/jax-series revision. Keep the render/studio branch for Actions cache visibility. Merge the studio branch into it before starting a new production. Keep the delivery file separate from source.
2. Edit a named shot, its layer, or the mix. Use a zero-based frame range with an exclusive end. The adjacent ranges must reproduce the episode clock exactly. Put a numeric `zoom` (1.0 is unchanged) or a three-number `target_shift` in a shot to adjust its framing. EP03 V2.1 has `camera_drop` in subscribe_loading. EP05 V3 stores its premiere title in premiere.overlay.heading. A rename also affects the edit monitor and phone artwork. The opening heading belongs to subscriber_goal in EP03 V2.1 and lockout in EP04. Keep the lower button in library/subscribe.py.
3. Set mode in build.json. Run `python studio/produce.py --check` and `python studio/check_scenes.py`. Commit the edit and push to render/studio. A push to studio/jax-series runs library checks only.
4. Check the build summary. Inspect the changed contact sheet in verified-build, plus any flagged frames. Use the published hash or artifact digest instead of transferring a master twice. Retain changes in the studio branch after validation.

| Mode | Action |
|---|---|
| auto | First export or automatic invalidation. Rebuild all missing dependencies, including a cold cache. |
| full | Ignore all previous pictures, overlays and audio. |
| preview | Draw first, middle, last and specified contact frames of selected shots. Leave shots empty for the whole episode. No master or release. |
| scenes | Force exactly the names in shots. Abort if stale pictures outside that list also need rebuilding. |
| overlay | Use the clean lossless opening and loading plates. Stop if a required base is missing. |
| audio | Remix on a mixer, stem-source or clock change. Fail if any picture would need rebuilding. |

This example forces one EP03 V2.1 shot on Actions.

```json
{"spec":"ep03v2","mode":"scenes","workers":2,"shots":["subscribe_loading"],"release":false}
```

Use auto when another asset changes. The cache includes independent closed-GOP 30 fps H.264 streams, frame statistics, SHA-256 hashes, clean plates and mix data. The assembler copies compressed video into one timeline. FFmpeg encodes AAC from the mixed FLAC. It verifies the exact frame count, geometry, audio duration, full decode, and changed cuts. Route validation runs on new 3D pictures. The source conflict checks still exercise the dual displays and the mouse sequence. Audio-only builds skip the scene worker.

The GL runtime cache is separate from the episode cache. Two workers balance shots by frame count. Each has its own context. A single changed scene uses one worker. GitHub can evict inactive caches. A scene entry is saved only after validation. Keep a verified MP4 separately. Each generation retains current shots, not every version of a shot. A code change in a shared renderer, rig, pose source or episode module conservatively rebuilds the timeline. A change to a named shot's parameters does not. Set-specific image or model updates affect the declared sets. Library previews and usage declarations are excluded from picture keys. A prompt implementation change affects the subscribe layer. The renderer should remain deterministic and should use absolute time.

## Build from the library

```sh
python studio/catalog.py find doorway
python studio/catalog.py resolve scene_subscribe_loading
python studio/templates/story.py ep04_lemon ep04_sour_face --out /tmp/shots.json
python studio/templates/outline.py last_subscriber --goal 100 --out /tmp/outline.json
```

The recipe compiler rebases the source shots onto consecutive timeline positions, keeps their stable IDs and resolves linked assets by ID after renames. Use templates.story.sample(shot, frame) in an initialized renderer to play a source shot. Its frames include the original episode's counters and props. The historical EP03 outline generator offers two story structures, last_subscriber and unexpected_guest. It identifies discontinuities, the proposed title and the continuous click interval. Adapt the set, story, counts and sound before rendering. An outline alone does not produce an episode.

For a new episode supply a named scene file, an episodes/NAME_clock.py with CUTS and END, an episode camera and frame adapter, the renderer, mix, route tests and delivery checker. Follow the EP03 adapter contracts. Allocate a clean plate only to a shot whose effects can be replayed without 3D state. Use `python studio/templates/story.py --register` only to refresh the original EP03 recipes. Never rewrite the episode's approved delivery.

## Delivery and timing

Release is off by default. Set release to true only for a requested public delivery. The isolated publish job downloads the verified artifact on Actions, checks SHA-256, creates a new release tagged by run and attempt, compares GitHub's asset digest and verifies the URL with HEAD. It cannot overwrite an earlier release. No benchmark creates a public release.

```sh
python studio/history/scene_runs.py --recent
python studio/history/scene_runs.py --estimate scenes --frames 80
python studio/history/production.py example_edit request
python studio/history/production.py example_edit code_ready
```

See [optional n8n monitoring](automation) for an on-demand status check. Record real request, code_ready, submitted, completed, published and delivered timestamps in production.jsonl if measuring total turnaround. Never infer writing time from runner timestamps. Use Actions metrics for the build itself. History groups full, scene, overlay, audio, preview and reuse jobs separately. It excludes failed runs from estimates. Estimates with one sample are observations, not guarantees.

## Delegated review

For a commissioned batch, preview the critical images first. Fix overlaps that obscure meaning. Inspect motion on both sides of each cut and listen through the complete mix with picture. Confirm the owner chose one of exactly two ideas. Self-review the remaining four stages. A signed waiver applies only to the named gate. Use Actions for the heavy work. Keep a single scope for each explicit edit. Keep source, temporary artifact and delivery commit distinct.

After downloading the verified build, run `python studio/postflight.py ep05 path/to/extracted-artifact` with the active episode ID. The report checks the master digest, named segments, contact coverage, adjacent frames, route evidence where applicable and episode-specific checks. Inspect the review sheet against the story. Only after final review, register the actual shot uses, lessons and verified direct download. No speculative catalog entries. Keep actual owner approvals separate from delegated decisions.

The library workflow calls `check_reviewed.py` to retest archived technical reports and compare the active shot uses with the original briefs. Keep the relevant version of the checker for previous deliveries. The current compact mixer tracks `mix_short.py` in the audio cache key. The new episode mixers track mix_pass.py and the WAV inputs in the active episode’s foley folder. A change to these inputs invalidates the mix without forcing a picture rebuild.
