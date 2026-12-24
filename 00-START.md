# JAX STUDIO · Handoff through Zero Budget

Copy [CODEX_PROMPT.txt](CODEX_PROMPT.txt) into the next Codex session. The prompt is in Vietnamese for the owner. Begin with the [entry point on main](https://github.com/18032010thanh-stack/jaxstory/blob/main/START_HERE.md) and [TAKEOVER.md](TAKEOVER.md). Verify the current [studio branch](https://github.com/18032010thanh-stack/jaxstory/tree/studio/jax-series) before relying on a snapshot. The first response is a seven-part read-only report in Vietnamese. Wait for explicit approval.

## Current selection

Keep the four [approved masters](HANDOFF.md#current-state) and the owner's [EP05 V1 selection](OWNER_DECISIONS.md). The [V1 receipt](studio/history/ep05_v1/SHA256SUMS) identifies the original MP4. The exact [V1 source](https://github.com/18032010thanh-stack/jaxstory/tree/6777ea27a8e30ed229b4ea6a0915b2edea7a84a3) is separate from the historical V3 renderer in this working tree. [EP04 upload copy](publishing/EP04-YouTube-Shorts.txt) is available separately.

No new episode is commissioned. The ledger starts empty. The old build settings cannot authorize a run. Do not import an earlier ledger or use the render branch as a starting point. Keep the [five gates](studio/automation/PIPELINE.md) and verify the owner’s latest instructions before any production. The permanent private key stays with its owner.

## Working files

Use a Git checkout of studio/jax-series for future work. A ZIP contains files at one revision and lacks the Git metadata required by the pipeline. Run these lightweight checks from the root of a clean checkout after approval.

```sh
python studio/pipeline.py status
python studio/check_pipeline.py
python studio/catalog.py check
python studio/check_library.py
```

For the complete download, see [the handoff snapshot](https://github.com/18032010thanh-stack/jaxstory/tree/handoff/through-ep05) and its PACK.md. Use the root of the extracted snapshot as the studio working tree. Other source snapshots describe historical versions only. Keep the reference videos, private signing key, chats and credentials outside public repositories.
