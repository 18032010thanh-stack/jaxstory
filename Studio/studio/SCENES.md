# Scene production

Use the [named timeline](episodes/ep03v2.scenes.json), [scene catalog](library/catalog/scenes), [measured costs](history/SCENE_RUNS.md) and [build request](build.json). GitHub Actions performs all rendering, mixing, encoding and decoding. The historical EP01–03 delivery URLs stay unchanged.

## Make an edit

1. Work from the current studio/jax-series revision. Keep the render/studio branch for Actions cache visibility. Merge the studio branch into it before starting a new production. Keep the delivery file separate from source.
2. Edit a named shot, its layer, or the mix. Use a zero-based frame range with an exclusive end. The adjacent ranges must reproduce the episode clock exactly. Put a numeric `zoom` (1.0 is unchanged) or a three-number `target_shift` in a shot to adjust its framing. The subscribe_loading shot also has `camera_drop`. Edit the opening copy under subscriber_goal.overlay.heading. Keep the lower button in library/subscribe.py.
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

Example of a forced local fix:

```json
{"spec":"ep03v2","mode":"scenes","workers":2,"shots":["subscribe_loading"],"release":false}
```

Use auto when another asset changes. The cache includes independent closed-GOP 30 fps H.264 streams, frame statistics, SHA-256 hashes, clean plates and mix data. The assembler copies compressed video into one timeline. FFmpeg encodes AAC from the mixed FLAC. It verifies the exact frame count, geometry, audio duration, full decode, and changed cuts. Route validation runs on new 3D pictures. The source conflict checks still exercise the dual displays and the mouse sequence. Audio-only builds skip the scene worker.

The GL runtime cache is separate from the episode cache. Two workers balance shots by frame count. Each has its own context. A single changed scene uses one worker. GitHub can evict inactive caches. A scene entry is saved only after validation. Keep a verified MP4 separately. Each generation retains current shots, not every version of a shot. A code change in a shared renderer, rig, pose source or episode module conservatively rebuilds the timeline. A change to a named shot's parameters does not. Surface image updates affect the home shots. A prompt implementation change affects the subscribe layer. The renderer should remain deterministic and should use absolute time.

## Build from the library

```sh
python studio/catalog.py find doorway
python studio/catalog.py resolve scene_subscribe_loading
python studio/templates/story.py street_walk doorway_view run_to_door --out /tmp/shots.json
python studio/templates/outline.py last_subscriber --goal 100 --out /tmp/outline.json
```

The recipe compiler rebases the source shots onto consecutive timeline positions, keeps their stable IDs and resolves linked assets by ID after renames. Use templates.story.sample(shot, frame) in an initialized renderer to play a source shot. Its frames include the original episode's counters and props. The outline generator offers two story structures, last_subscriber and unexpected_guest. It identifies discontinuities, the proposed title and the continuous click interval. Adapt the set, story, counts and sound before rendering. An outline alone does not produce an episode.

For a new episode supply a named scene file, an episodes/NAME_clock.py with CUTS and END, an episode camera and frame adapter, the renderer, mix, route tests and delivery checker. Follow the EP03 adapter contracts. Allocate a clean plate only to a shot whose effects can be replayed without 3D state. Use `python studio/templates/story.py --register` only to refresh the original EP03 recipes. Never rewrite the episode's approved delivery.

## Delivery and timing

Release is off by default. Set release to true only for a requested public delivery. The isolated publish job downloads the verified artifact on Actions, checks SHA-256, creates a new release tagged by run and attempt, compares GitHub's asset digest and verifies the URL with HEAD. It cannot overwrite an earlier release. No benchmark creates a public release.

```sh
python studio/history/scene_runs.py --recent
python studio/history/scene_runs.py --estimate scenes --frames 80
python studio/history/production.py example_edit request
python studio/history/production.py example_edit code_ready
```

Record real request, code_ready, submitted, completed, published and delivered timestamps in production.jsonl if measuring total turnaround. Never infer writing time from runner timestamps. Use Actions metrics for the build itself. History groups full, scene, overlay, audio, preview and reuse jobs separately. It excludes failed runs from estimates. Estimates with one sample are observations, not guarantees.
