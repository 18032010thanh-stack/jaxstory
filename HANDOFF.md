# Jax Studio handoff · EP05 V2 for review

**New handoff:** Follow [the understanding check](TAKEOVER.md) first. Report your findings in Vietnamese with evidence from the current studio revision. Stop for the user to review and approve your understanding before making changes or running any production task.

[Copy the Codex prompt](CODEX_PROMPT.txt) · [Series rules](studio/series.json) · [Build guide](studio/SCENES.md) · [Benchmarks](studio/history/EP03_BENCHMARK.md)

## Current state

[EP05 V2 · Zero Budget](studio/episodes/ep05.md) is the first original story. [Download the review MP4](https://raw.githubusercontent.com/18032010thanh-stack/jaxstory/89185424547dbbb9d7a6f369b8162a7f5e0d287a/JAX-EP05-V2-Zero-Budget-1080p.mp4) · [Validation record](studio/history/ep05_v2). The user chose the miniature-city premise. The cut awaits feedback. Preserve the four approved deliveries and distinguish this review from approval. EP04 V3.1 ended the reference phase.

| Episode | Approved master | What carries forward |
|---|---|---|
| EP01 | [Giant Donut](https://raw.githubusercontent.com/18032010thanh-stack/jaxstory/a7e695e681bab026df74810e9a7d5f11dcbc7937/Royalty-Funk/Slow/Jax-Super-Slowed-082x.mp4) | Original hair and outfits, full arms, lowered-pitch music |
| EP02 V2 | [10 subscribers](https://raw.githubusercontent.com/18032010thanh-stack/jaxstory/9ca77539854f897185b4ac46f1af2e25cbbb6822/Jax-EP02-10-Subscribers-1080p.mp4) | Paired TV and phone, single continuous click recording, direct reveal |
| EP03 V2.1 | [100 subscribers](https://raw.githubusercontent.com/18032010thanh-stack/jaxstory/5501f36462cd87b94f73d7baf9f39b1e08e935b0/Jax-EP03-V2.1-1080p.mp4) | Fixed house, continuous paths, lower Subscribe prompt |
| EP04 V3.1 | [No Reaction](https://raw.githubusercontent.com/18032010thanh-stack/jaxstory/a3e898950e40ccf823f6507e00d933f5155a570d/JAX-EP04-V3.1-No-Reaction-1080p.mp4) | Direct lockout, earned confidence, audience growth and an original sound pass |

The [current request](studio/build.json) targets **ep05** in auto mode with public release disabled. EP03 V2.1 uses the ep03v2 adapter with the lower prompt. The older V2 contact sheet and EP02 top prompt are historical. Preserve these records. Do not run the old build when starting a new episode.

## EP05 V2 review notes

The user liked the miniature Jax riding the cannon and the paper rocket that gives Mimi a clown nose. Preserve both beats in any revision unless directed otherwise. The following changes respond to V1 feedback. The user has yet to assess them in V2.

| Time | What to check in the [V2 frames](studio/history/ep05_v2/review.jpg) and video |
|---|---|
| 0–3.5 s | Let the street read as a full-size city before revealing the board. The shoe enters around 1.4 s and meets the hotel at 2 s. The vehicles still have angular, stylized silhouettes that may give the scale away. |
| 4 s | Ziggy presses the second tower inward with both hands. Check contact throughout the squeeze. |
| 10 s | The portrait playback screen shows the stomp, timecode and progress bar. |
| 13–16 s | Jax restores the same HOTEL in the same place before filming. The turret seats on the chassis and the little driver stays behind it. |
| 22–26 s | Follow the shot from the muzzle to the red nose and confetti. All three bright phone screens must show the film as the camera pulls back. |

Use the [shot notes](studio/episodes/ep05.md), [contact measurements](studio/history/ep05_v2/routes.json), [sound cues](studio/history/ep05_v2/audio.json) and [V1 archive](studio/history/ep05_v1) for comparison. The [episode record](studio/episodes/ep05.json) identifies the exact render source, delivery commit and checksum. The studio branch also includes the later verification records. Keep this review separate from the four approved masters. The next step is user feedback on V2. No further cut or episode has been requested.

## Asset decision for every shot

1. List the props, actors, sets and actions for the original story. Search the [asset browser and usage history](studio/LIBRARY.md), [scene recipes](studio/templates/story.py), [motion gallery](studio/library/motion) and [known issues](studio/history/incidents).
2. Use the whole existing set when it fits. For example, keep the sofa and shelves inside [Jax's house](studio/library/home.py) for another living room scene.
3. For the sofa in a different room, call `furnishings.sofa(m)` at its new anchor. Keep the existing living room intact. For a new extraction, test both placements and register the source and rights.
4. Check the [award variants](studio/library/awards.py), [furnishings](studio/library/furnishings.py), [tabletop props](studio/library/tabletop.py), [access gate](studio/library/access.py) and [material presets](studio/library/materials.py). The 100M trophy used in EP03 is a separate asset from a 100K plaque. Build missing items only when useful.

## Creative defaults

- Jax, Mimi and Ziggy keep their original faces, hair, proportions and outfits until explicitly changed. Theo, Ben and Ace are available guests. Each story stands alone. Subscriber counts may reset. Do not guess a new milestone from the last episode.
- Preserve the main story and motivate arrivals and exits. From EP04 start directly with bullying. Keep the revealed count climbing through and beyond one million. For small props prefer freely licensed downloadable 3D models. Establish the set before blocking movement. Verify spatial continuity, contacts and sight lines. From EP04 onward, new beats can extend the beginning, middle, ending or any combination. There is no fixed allowance per addition. Keep the entire finished Short at or below 40 seconds (1,200 frames at 30 fps), including the hook and ending. Trim or tighten other beats if needed. Do not pad to 40 seconds.
- Reserve Jax’s confident smirk for a genuine success. Let characters bounce naturally when walking, laughing, recoiling or jumping. Match amplitude and timing to the action. Favor locked cameras and straight pushes. Use a few purposeful cinematic angles.
- Vertical 1080 × 1920, 30 fps, English on screen, no dialogue. Start the single Royalty Funk 0.82× bed on frame zero with pitch lowered. Write a fresh cue sheet and mix for every episode from the isolated sound bank. Keep reactions and effects separate. Avoid abrupt gain changes.
- For a loading sequence, synchronize all visible devices from 0 to 99% (phone only in the EP04 corridor), play the isolated click_run once without slicing, and cut straight to the result. Keep the [530 px Subscribe button](studio/library/subscribe.py), cursor and rings below center at EP01 scale. Reframe or crop the goal before moving the button. Use the character's full shoulder-connected arm for physical taps.

## Production and delivery

Always include a verified direct GitHub MP4 download link with every video delivery, including review cuts. Use a release asset or a raw URL pinned to a delivery commit. Keep review status separate from approval.

1. Check the latest user message and the scope requested. If asked for analysis only, stop at analysis. For production, plan original shots from the brief, then build on the current studio branch. Keep private uploads and transcripts out of the public repository.
2. Use `python studio/catalog.py find phone` or `python studio/catalog.py resolve scene_subscribe_loading`. Use the [original plan compiler](studio/templates/original.py) to create a fresh draft. Legacy templates retain their source props and screen values. Adapt the new episode clock, scene file, renderer, mix, route and delivery checks. Point build.json at the new episode before pushing.
3. Run lightweight preflight from the repository root. Use `python studio/produce.py --check`, `python studio/check_scenes.py`, `python studio/check_library.py` and `python studio/check_original.py`. Keep heavy work on GitHub. Sync the persistent render/studio branch with the studio source and push only when the request is ready.
4. Preview new shots and important contact frames. Use auto for a first build and strict scenes, overlay or audio for edits. See [cache behavior](studio/SCENES.md). If cache eviction blocks a strict edit, use auto when a rebuild is needed. Avoid repeating full visual review of unchanged footage.
5. Read the Actions summary and verify the requested output. Public release is off by default. The release job is implemented but was not exercised by the benchmark. For requested public delivery verify the actual link and digest. Keep the final source, incident fixes and [timings](studio/history/SCENE_RUNS.md) on studio/jax-series. Update this handoff when an episode is approved.

## Open checks

- Verify cache availability on each build. Shared source changes can still require a full picture rebuild. Use [real timings](studio/history/SCENE_RUNS.md) for estimates.
- Listen for residual background audio in isolated clips (BUG_010). Keep audio, physical contacts and the user’s editorial approval separate from automated checks.
- The [manual n8n example](studio/automation) reads public run metadata only. No service or paid integration is required.

## Where the files live

The studio source, workflow definitions, models, motion data, textures and reports are tracked on `studio/jax-series`. The [original timing audit](studio/history/before_scene_cache/Jax-Actions.csv) and [offline timing report](studio/history/before_scene_cache/Jax-EP03-timing.html) predate the scene cache. Use [scene measurements](studio/history/SCENE_RUNS.md) for current estimates.

The approved exports above stay at their pinned commits. The [audio loader](studio/library/audio.py) retrieves the [existing mix and effect archives](https://github.com/18032010thanh-stack/jaxstory/tree/a7e695e681bab026df74810e9a7d5f11dcbc7937/Royalty-Funk) on Actions and checks their SHA-256 digests. Generated caches can be rebuilt. A fresh session needs no prior workspace or chat transcript. Use the latest original story brief.
