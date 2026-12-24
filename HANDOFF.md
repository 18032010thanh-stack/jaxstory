# Jax Studio handoff · Studio-reviewed shorts

**New handoff:** Follow [the understanding check](TAKEOVER.md) first. Report your findings in Vietnamese with evidence from the current studio revision. Stop for the user to review and approve your understanding before making changes or running any production task.

[Copy the Codex prompt](CODEX_PROMPT.txt) · [Series rules](studio/series.json) · [Build guide](studio/SCENES.md) · [Benchmarks](studio/history/EP03_BENCHMARK.md)

## Current state

Read [the current owner decisions](OWNER_DECISIONS.md) first. Use [EP05 V1](studio/history/ep05_v1/) unchanged. EP06 V1 and EP07 V1 remain on editorial hold. The owner assigned idea 1 to EP06 V2 and idea 2 to EP07 V2, in that order. Both V2 cuts passed all five stages under delegated review. See [production](studio/production.json) for evidence. EP08 V1 is archived. The owner chose idea 2, The Pillow Save, for EP08 V2. This 37-second revision passed all five gates under delegated review. The reference stays private. A new commission and a new choice are needed to start the next episode. Only the V2 cuts listed below are current for EP06 and EP07. Preserve the four owner-approved cuts below. EP04 V3.1 closed the initial reference series. The EP08 request applies to this episode only. Read the latest brief before doing any more work.

- [EP08 V2 · The Pillow Save](https://raw.githubusercontent.com/18032010thanh-stack/jaxstory/3248477a9370f931f1e8640a41f38484a2ff1348/JAX-EP08-V2-The-Pillow-Save-1080p.mp4) · [37 s · Studio review](studio/history/ep08_v2/README.md) · [Shots](studio/episodes/ep08v2.scenes.json)
- [EP08 V1 · One Quiet Bite](https://raw.githubusercontent.com/18032010thanh-stack/jaxstory/3e18380b0452c2ee200f2d2b731ffa6bdebbaaed/JAX-EP08-V1-One-Quiet-Bite-1080p.mp4) · [36 s · Studio review](studio/history/ep08_v1/README.md) · [Shots](studio/episodes/ep08.scenes.json)
- [EP07 V2 · Your Turn](https://raw.githubusercontent.com/18032010thanh-stack/jaxstory/4d55e040f7bcb09848b3f13d45ada8403323cb88/JAX-EP07-V2-Your-Turn-1080p.mp4) · [34 s · Studio review](studio/history/ep07_v2/README.md) · [Shots](studio/episodes/ep07v2.scenes.json)
- [EP06 V2 · The Last Finisher](https://raw.githubusercontent.com/18032010thanh-stack/jaxstory/bb90e22f69bf228ae60e36e4d46b5a447f035396/JAX-EP06-V2-The-Last-Finisher-1080p.mp4) · [36 s · Studio review](studio/history/ep06_v2/README.md) · [Shots](studio/episodes/ep06v2.scenes.json)
- [EP07 V1 · Mute Me](https://raw.githubusercontent.com/18032010thanh-stack/jaxstory/9341856d443433c256ecd6326dc8af4ee812fae7/JAX-EP07-Mute-Me-1080p.mp4) · [25 s](studio/history/ep07_v1/README.md) · [Shots](studio/episodes/ep07.scenes.json)
- [EP06 V1 · Unicone](https://raw.githubusercontent.com/18032010thanh-stack/jaxstory/189cc7d281b021669a5cb4b66a33fe7d315b70de/JAX-EP06-Unicone-1080p.mp4) · [20.4 s](studio/history/ep06_v1/README.md) · [Shots](studio/episodes/ep06.scenes.json)
- [EP05 V3 · Zero Budget](https://raw.githubusercontent.com/18032010thanh-stack/jaxstory/f18e9f71365b1f098b9d4929089ca9cf7f8da5bd/JAX-EP05-V3-Zero-Budget-1080p.mp4) · [37.2 s](studio/history/ep05_v3/README.md) · [Shots](studio/episodes/ep05.scenes.json)

| Episode | Approved master | What carries forward |
|---|---|---|
| EP01 | [Giant Donut](https://raw.githubusercontent.com/18032010thanh-stack/jaxstory/a7e695e681bab026df74810e9a7d5f11dcbc7937/Royalty-Funk/Slow/Jax-Super-Slowed-082x.mp4) | Original hair and outfits, full arms, lowered-pitch music |
| EP02 V2 | [10 subscribers](https://raw.githubusercontent.com/18032010thanh-stack/jaxstory/9ca77539854f897185b4ac46f1af2e25cbbb6822/Jax-EP02-10-Subscribers-1080p.mp4) | Paired TV and phone, single continuous click recording, direct reveal |
| EP03 V2.1 | [100 subscribers](https://raw.githubusercontent.com/18032010thanh-stack/jaxstory/5501f36462cd87b94f73d7baf9f39b1e08e935b0/Jax-EP03-V2.1-1080p.mp4) | Fixed house, continuous paths, lower Subscribe prompt |
| EP04 V3.1 | [No Reaction](https://raw.githubusercontent.com/18032010thanh-stack/jaxstory/a3e898950e40ccf823f6507e00d933f5155a570d/JAX-EP04-V3.1-No-Reaction-1080p.mp4) | Direct lockout, earned confidence, audience growth and an original sound pass |

The [current request](studio/build.json) is the last production configuration. Never push it as a placeholder. EP03 V2.1 uses the ep03v2 adapter. EP02's top prompt and earlier music offsets are historical.

## Historical EP05 V3 brief (superseded)

The miniature cannon, clown nose, share and continuous pullback were specific to EP05. Leave the buildings as they are. See [V2 history](studio/history/ep05_v2/) and [V3 production notes](studio/episodes/ep05.md).

## Delegated review

Keep compact sets and the mouse action. Use the [five gates](studio/automation/PIPELINE.md). Wait for the owner to choose one of two original ideas. Only accept an owner-signed waiver for the current step. Keep humor optional and transitions purposeful. Follow [the current review process](studio/SCENES.md#delegated-review) and log each decision. This batch does not authorize recurring uploads.

## Asset decision for every shot

1. List the props, actors, sets and actions for the original story. Search the [asset browser and usage history](studio/LIBRARY.md), [scene recipes](studio/templates/story.py), [motion gallery](studio/library/motion) and [known issues](studio/history/incidents).
2. Use the whole existing set when it fits. For example, keep the sofa and shelves inside [Jax's house](studio/library/home.py) for another living room scene.
3. For the sofa in a different room, call `furnishings.sofa(m)` at its new anchor. Keep the existing living room intact. For a new extraction, test both placements and register the source and rights.
4. Check the [award variants](studio/library/awards.py), [furnishings](studio/library/furnishings.py), [tabletop props](studio/library/tabletop.py), [access gate](studio/library/access.py) and [material presets](studio/library/materials.py). The 100M trophy used in EP03 is a separate asset from a 100K plaque. Build missing items only when useful.

## Creative defaults

- Jax, Mimi and Ziggy keep their original faces, hair, proportions and outfits until explicitly changed. Theo, Ben and Ace are available guests. Each story stands alone. Subscriber counts may reset. Do not guess a new milestone from the last episode.
- Preserve the main story and motivate arrivals and exits. Open on a clear story hook. Family help can drive the action. Include rivals only when the story calls for them. Keep the revealed count climbing through and beyond one million. For small props prefer freely licensed downloadable 3D models. Establish the set before blocking movement. Verify spatial continuity, contacts and sight lines. From EP04 onward, new beats can extend the beginning, middle, ending or any combination. There is no fixed allowance per addition. Keep the entire finished Short at or below 40 seconds (1,200 frames at 30 fps), including the hook and ending. Trim or tighten other beats if needed. Do not pad to 40 seconds.
- Reserve Jax’s confident smirk for a genuine success. Let characters bounce naturally when walking, laughing, recoiling or jumping. Match amplitude and timing to the action. Favor locked cameras and straight pushes. Use a few purposeful cinematic angles.
- Vertical 1080 × 1920, 30 fps, English on screen, no dialogue. Start the existing 0.82× lowered-pitch bed at frame zero. Design action effects anew and write a fresh cue sheet and mix for each episode. Reuse the music and isolated vocal reactions with new timing. Keep reactions and effects separate. Avoid abrupt gain changes.
- For a loading sequence, synchronize all visible devices from 0 to 99% (phone only in the EP04 corridor), play the isolated click_run once without slicing, and cut straight to the result. Keep the mouse action. Use the character's full shoulder-connected arm for physical taps.

## Production and delivery

Always include a verified direct GitHub MP4 download link with every video delivery, including review cuts. Use a release asset or a raw URL pinned to a delivery commit. Keep review status separate from approval.

1. Check the latest user message, scope and `python studio/pipeline.py status`. If asked for analysis only, stop at analysis. For production, plan original shots from the brief, then build on the current studio branch. Keep private uploads and transcripts out of the public repository.
2. Use `python studio/catalog.py find phone` or `python studio/catalog.py resolve scene_subscribe_loading`. Use the [original plan compiler](studio/templates/original.py) to create a fresh draft. Legacy templates retain their source props and screen values. Adapt the new episode clock, scene file, renderer, mix, route and delivery checks. Point build.json at the new episode before pushing.
3. Record preparation and select preview mode before preflight. Run lightweight preflight from the repository root. Use `python studio/produce.py --check`, `python studio/check_scenes.py`, `python studio/check_library.py` and `python studio/check_original.py`. Keep heavy work on GitHub. Sync the persistent render/studio branch with the studio source and push only when the request is ready.
4. Preview critical shots and register the inspected run IDs before requesting a master. Use auto for a first build and strict scenes, overlay or audio for edits. See [cache behavior](studio/SCENES.md). If cache eviction blocks a strict edit, use auto when a rebuild is needed. Avoid repeating full visual review of unchanged footage.
5. Read the Actions summary and verify the requested output. Public release is off by default. The release job is implemented but was not exercised by the benchmark. For requested public delivery verify the actual link and digest. Keep the final source, incident fixes and [timings](studio/history/SCENE_RUNS.md) on studio/jax-series. Update this handoff when an episode is approved.

## Open checks

- Verify cache availability on each build. Shared source changes can still require a full picture rebuild. Use [real timings](studio/history/SCENE_RUNS.md) for estimates.
- Listen for residual background audio in isolated clips (BUG_010). Keep audio, physical contacts and the user’s editorial approval separate from automated checks.
- The [manual n8n example](studio/automation) reads public run metadata only. No service or paid integration is required.

## Where the files live

The studio source, workflow definitions, models, motion data, textures and reports are tracked on `studio/jax-series`. The [original timing audit](studio/history/before_scene_cache/Jax-Actions.csv) and [offline timing report](studio/history/before_scene_cache/Jax-EP03-timing.html) predate the scene cache. Use [scene measurements](studio/history/SCENE_RUNS.md) for current estimates.

The approved exports above stay at their pinned commits. The [audio loader](studio/library/audio.py) retrieves the [existing mix and effect archives](https://github.com/18032010thanh-stack/jaxstory/tree/a7e695e681bab026df74810e9a7d5f11dcbc7937/Royalty-Funk) on Actions and checks their SHA-256 digests. Generated caches can be rebuilt. A fresh session needs no prior workspace or chat transcript. Use the latest original story brief.
