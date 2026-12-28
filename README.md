# Jax Studio

**Continue the active Vietnamese project at [CONTINUE.md](https://github.com/18032010thanh-stack/jaxstory/blob/viet/ben-may-assets/CONTINUE.md) on `viet/ben-may-assets`.** The owner has approved takeover. Skip the seven-part report, capability tests and a full reread. Use only the context needed for the next request. This branch covers the English episode series.

**[Five production gates](studio/automation/PIPELINE.md)** · [Owner decisions and EP05 V1](OWNER_DECISIONS.md) · [Project handoff](HANDOFF.md) · [Codex prompt](CODEX_PROMPT.txt) · [Project instructions](AGENTS.md)

Short, dialogue-free 3D stories about subscribers. [Series decisions](studio/series.json) · [EP01](studio/episodes/ep01.json) · [EP02](studio/episodes/ep02.json) · [EP03](studio/episodes/ep03.json) · [Production history](studio/history) · [Visual fixes](studio/history/quality.md)

## Codex skill

Open this branch in Codex and invoke [`$jax-studio`](.agents/skills/jax-studio/SKILL.md). For example, ask it to compare new proposals with [the five selected stories](.agents/skills/jax-studio/references/direction.md) without changing production. For a portable install, place the `jax-studio` skill folder under `~/.agents/skills/` and work from a trusted studio checkout. The engine and library stay in this repository.

Run `python .agents/skills/jax-studio/scripts/review.py` from this root for a read-only worksheet. Supply `--ideas PATH` to inspect a draft pair or `--brief PATH` to list shot and contact frames. [Production guide](.agents/skills/jax-studio/references/production.md)

## Scene production

[Selective build guide](studio/SCENES.md) · [Asset browser and scene recipes](studio/LIBRARY.md) · [Historical EP05 V3 timeline](studio/episodes/ep05.scenes.json) · [Measured timings](studio/history/SCENE_RUNS.md) · [Workflow](.github/workflows/scenes.yml)

Use the persistent `render/studio` branch for builds. The library and approved history live on `studio/jax-series`. [Optional read-only n8n check](studio/automation)

## Cut selection and archived reviews

[EP07 V2 · I Saved You a Seat](https://raw.githubusercontent.com/18032010thanh-stack/jaxstory/93bbf10fbf06b55612abaf2fb1f508345bc129fe/JAX-EP07-V2-I-Saved-You-a-Seat-1080p.mp4) · [Review](studio/history/ep07_v2/) · [Brief](studio/templates/ep07v2.brief.json). Studio review complete. Awaiting owner feedback.

[EP07 V1 · I Saved You a Seat](https://raw.githubusercontent.com/18032010thanh-stack/jaxstory/1b784e1b0040f87a6a8239b9103f883ffe626d76/JAX-EP07-I-Saved-You-a-Seat-1080p.mp4) · [Review](studio/history/ep07_v1/) · [Brief](studio/templates/ep07.brief.json). Superseded for review by V2.

[EP06 V2 · They Ruined His Art](https://raw.githubusercontent.com/18032010thanh-stack/jaxstory/e426751bd853ef5e586d748f551cc28f8fdec0ae/JAX-EP06-V2-They-Ruined-His-Art-1080p.mp4) · [Review record](studio/history/ep06_v2/) · [Brief](studio/templates/ep06v2.brief.json) · [V1 archive](studio/history/ep06_v1/). All five stages complete. Owner approved EP06 V2. EP05 V1 remains unchanged.

The owner selected [EP05 V1](studio/history/ep05_v1/) unchanged. [Start here](00-START.md) for the current handoff. New production is locked.

- [Historical alternative · EP05 V3 · Zero Budget](https://raw.githubusercontent.com/18032010thanh-stack/jaxstory/f18e9f71365b1f098b9d4929089ca9cf7f8da5bd/JAX-EP05-V3-Zero-Budget-1080p.mp4) · [37.2 s](studio/history/ep05_v3/README.md) · [Shots](studio/episodes/ep05.scenes.json)

[Approved EP04 V3.1](https://raw.githubusercontent.com/18032010thanh-stack/jaxstory/a3e898950e40ccf823f6507e00d933f5155a570d/JAX-EP04-V3.1-No-Reaction-1080p.mp4) · [Validation record](studio/history/ep04_v31). EP05 begins original stories without a reference video. [Original outline](studio/templates/original.py) · [Example input](studio/templates/original.example.json)

## Earlier cuts

[Approved EP03 V2.1](https://raw.githubusercontent.com/18032010thanh-stack/jaxstory/5501f36462cd87b94f73d7baf9f39b1e08e935b0/Jax-EP03-V2.1-1080p.mp4) uses the original lower Subscribe prompt and the V2 mix. The build tests never overwrite this file.


[EP03 V2](studio/history/ep03_v2) · [Set review](studio/history/ep03_v2/empty_sets.jpg) · [Scene route](studio/episodes/ep03v2.py) · [Free texture sources](studio/library/surfaces)

Use `jax_house` before staging characters. The camera axes share a single floor. The press crew, faceted award, two-phone drop and live subscriber count are indexed by name. V2 starts the music with the first picture.

## Start here

[Animated pose gallery](studio/library/motion) · [Incident register](studio/history/incidents) · [Approved EP02 V2 review](studio/history/ep02_v2/review.jpg) · [EP03 review](studio/history/ep03/review.jpg) · [Current timing table](studio/history)

[![Character motions](studio/library/motion/poses.jpg)](studio/library/motion)

### Use a pose by name

The library holds full R6 tracks, sampled at 30 fps. Each JSON includes the actor, episode, first frame, contact or review frame, torso transform, facial state and any arm overrides, kneeling anchors or props. WebP previews are sampled at 10 fps. Each reusable track is isolated from the source set. Place a desk or chair for seated poses. Sampled motion is held between keys. Speeds below 1 repeat frames.

In an episode with the shared renderer initialized, pass local time in seconds and a common transform for paired motions.

```python
from library.poses import play
from stage import T, Y

origin = T(0, .04, 0) @ Y(-5)
play("shoulder_strike", seconds, origin)
play("fall_and_drop_hat", seconds, origin)
```

For an independent shot, `play("show_subscriber_count", seconds, who="k", phone_data={"n": 5000})` replaces the performer and displayed count. Run the portrait setup first for phone scenes. `props=False` hides held objects. `play("surprised_turn", 12/30)` freezes frame 12. Place the two bow roots on opposite sides of the lead. The bow phases are already offset. Keep any attached audio in sync if changing the speed.

The gallery uses original source poses, with the same transforms applied to arms and props when moving an actor. It does not embed the original cameras, soundtrack, or sets. Retargeting needs a visual pass for hair, accessory and contact clearance. Preserve approved filenames as permanent playback keys when adding catalog aliases.

### Find, log and revisit a defect

```sh
python studio/catalog.py find "cry"
python studio/catalog.py resolve press_subscribe
python studio/issues.py find --frame 633
python studio/issues.py find monitor
python studio/issues.py check
python studio/check_library.py
python studio/selftest.py studio/history/ep02_v2
```

Use `python studio/issues.py open --help` to log an incident. Include a descriptive name, episode, source file, suspected cause, retest instructions and relevant frame numbers. Link catalog assets by name. Use `resolve` with a fix and evidence path relative to `studio/history`. The command refreshes the register and preserves the original report. Historical entries include only available evidence. A risk marked monitor still requires human review.

### Production checks

The [library workflow](.github/workflows/studio-checks.yml) runs on studio changes. It checks the locked asset hashes, source frames, arm and prop matrices, audio cues, delivery metadata, incident links and loading sequence. GitHub Actions exercises the 5 rigs and the EP02 phone and TV for frames 580–685. The separate [extractor](.github/workflows/motion.yml) regenerates previews on the pose-review branch when the extraction code changes. Review its output before replacing a track. The original episode and delivery branches remain separate.

## Reuse

Start with an English action name. Catalog filenames, aliases and IDs all resolve to the same Python function or source asset. The underlying meshes and engine are shared with the approved EP01 build. There is no need to copy an animation between episodes.

```sh
python studio/catalog.py browse out/JAX-Studio-Assets.html
python studio/catalog.py uses sofa
python studio/catalog.py find phone
python studio/catalog.py resolve tap_channel
python studio/catalog.py check
python studio/selftest.py
```

Use the catalog rename command for stored entries. Follow the [library guide](studio/LIBRARY.md) for discovered entries. It keeps the ID and the old name as an alias. For a source file move, update its source field and run the checks. [Examples and camera/prop references](studio/library/catalog) are mapped to zero-based frames. Character files remain subject to their creators' terms. See the [Town Story Engine license](jax_donut/Town-Story-Engine-LICENSE.txt) and [font notices](jax_donut/README.md).

## Historical picture and audio examples

Current episodes start the 0.82× stem on frame zero. Keep the lower Subscribe prompt. The original EP03 uses 31 shots over 41.13 seconds. [Scene timeline](studio/episodes/ep03_clock.py) · [Scene code](studio/episodes/ep03.py) · [Mix](studio/mix03.py) · [Workflow](.github/workflows/jax-100.yml). A single streamer at 99 sets up the burst at the end. Jax catches a dropped award and earns a shout-out. The creator's post explains the jump from 100 to a million. The [report](studio/history/ep03) includes the cue sheet, measured loudness and frame checks.

EP02 uses 22 shots with an extra 90 frames before the interrupted party. [Scene logic](studio/episodes/ep02.py) and [audio cues](studio/mix.py) share a 30 fps clock. [Reusable movements](studio/library/actions.py) include press, pose, run, celebration and apology. [The party set](studio/library/party_room.py) owns the live counter, hat, goal and balloons.

All rendering, mixing and encoding run on GitHub Actions. The [workflow](.github/workflows/jax-10.yml) runs on pushes to the EP02 render branch that change its source or workflow. For current episodes use [render/studio and the named build request](studio/SCENES.md). Start with preview mode for a contact sheet. The full pass checks raw frames before graphics, rejects identical neighbors, probes the encoded streams and decodes the finished movie. Inspect the contact sheet manually as well.

The audio library reads the approved EP01 archives by commit and verifies their SHA-256 digests. The 65 named clips include extracted reactions, bells, taps and impacts. Some isolated clips can contain residual sound. Inspect any new combination before release. EP02 starts 268 frames into the approved slowed stem. The original EP03 opens with effects and starts the continuous music at frame 96. Only music uses the 0.82x rate.

**Music credit for the description**

Song: LXNGVX, Maestro Chives - Royalty Funk  
Music provided by NoCopyrightSounds  
Free Download/Stream: https://ncs.io/royaltyfunk  
Edit: 0.82x, lowered pitch.

## Timing

```sh
python studio/history/timing.py 743
python studio/history/timing.py 743 --refresh
python studio/history/monitor.py RUN_ID 743
```

The last two commands use a GitHub CLI login with read access. The estimate is the median of each comparable run's fixed overhead plus measured seconds per frame times the target count. The interval is a range of scaled observations, not a service guarantee. The monitor sleeps to the forecast, checks less frequently on slower runners, and saves completed history locally. Failed runs and preview samples are excluded from full-render forecasts. EP01 counts refer only to the Donut picture jobs. Audio and download workflows are separate. [Channel statistics](studio/history/channel.csv) remain empty until measured.
