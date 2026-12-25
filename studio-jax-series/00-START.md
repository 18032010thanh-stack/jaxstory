# JAX STUDIO · EP06 V2 approved

Copy [CODEX_PROMPT.txt](CODEX_PROMPT.txt) into the next Codex session. The prompt is in Vietnamese for the owner. Begin with the [entry point on main](https://github.com/18032010thanh-stack/jaxstory/blob/main/START_HERE.md) and [TAKEOVER.md](TAKEOVER.md). Verify the current [studio branch](https://github.com/18032010thanh-stack/jaxstory/tree/studio/jax-series) before relying on a snapshot. The first response is a seven-part read-only report in Vietnamese. Wait for explicit approval.

## New production resources

[JAX20 library and stills](studio/library/jax20/README.md) · [Asset search](studio/LIBRARY.md) · [Current cast mapping](studio/series.json)

S01–S15 are development IDs. No mapping to episode numbers or production approval is implied. AI4 has not delivered S16–S20.

## Current selection

[EP07 V2 · I Saved You a Seat](https://raw.githubusercontent.com/18032010thanh-stack/jaxstory/93bbf10fbf06b55612abaf2fb1f508345bc129fe/JAX-EP07-V2-I-Saved-You-a-Seat-1080p.mp4) · [Review](studio/history/ep07_v2/) · [Brief](studio/templates/ep07v2.brief.json). Studio review complete. Awaiting owner feedback.

[EP07 V1 · I Saved You a Seat](https://raw.githubusercontent.com/18032010thanh-stack/jaxstory/1b784e1b0040f87a6a8239b9103f883ffe626d76/JAX-EP07-I-Saved-You-a-Seat-1080p.mp4) · [Review](studio/history/ep07_v1/) · [Brief](studio/templates/ep07.brief.json). Superseded for review by V2.

[EP06 V2 · They Ruined His Art](https://raw.githubusercontent.com/18032010thanh-stack/jaxstory/e426751bd853ef5e586d748f551cc28f8fdec0ae/JAX-EP06-V2-They-Ruined-His-Art-1080p.mp4) · [Review record](studio/history/ep06_v2/) · [Brief](studio/templates/ep06v2.brief.json) · [V1 archive](studio/history/ep06_v1/). All five stages complete. Owner approved EP06 V2. EP05 V1 remains unchanged.

Keep the four [approved masters](HANDOFF.md#current-state) and the owner's [EP05 V1 selection](OWNER_DECISIONS.md). The [V1 receipt](studio/history/ep05_v1/SHA256SUMS) identifies the original MP4. The exact [V1 source](https://github.com/18032010thanh-stack/jaxstory/tree/6777ea27a8e30ed229b4ea6a0915b2edea7a84a3) is separate from the historical V3 renderer in this working tree. [EP04 upload copy](publishing/EP04-YouTube-Shorts.txt) is available separately.

The owner delegated the EP07 selection and production. The ledger contains all five completed stages. Wait for feedback before any new production. The old build settings cannot authorize a run. Do not import an earlier ledger or use the render branch as a starting point. Keep the [five gates](studio/automation/PIPELINE.md) and verify the owner’s latest instructions before any production. The permanent private key stays with its owner.

## Working files

Use a Git checkout of studio/jax-series for future work. A ZIP contains files at one revision and lacks the Git metadata required by the pipeline. Run these lightweight checks from the root of a clean checkout after approval.

```sh
python studio/pipeline.py status
python studio/check_pipeline.py
python studio/catalog.py check
python studio/check_library.py
```

For the historical download through EP05, see [the handoff snapshot](https://github.com/18032010thanh-stack/jaxstory/tree/handoff/through-ep05) and its PACK.md. Use the root of the extracted snapshot as the studio working tree. Other source snapshots describe historical versions only. Keep the reference videos, private signing key, chats and credentials outside public repositories.
