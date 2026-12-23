# JAX STUDIO · Codex handoff · EP05 V2

**EP04 V3.1 is the last approved cut. EP05 V2, Zero Budget, awaits feedback.** This archive records a handoff. It does not authorize production.

## Start a new Codex session

1. Keep the ZIP intact as a backup. Upload it to the new session or open the extracted folder. Copy [CODEX_PROMPT.txt](CODEX_PROMPT.txt) into the chat. The repository is [18032010thanh-stack/jaxstory](https://github.com/18032010thanh-stack/jaxstory).
2. Read [START_HERE.md](START_HERE.md) and [TAKEOVER.md](TAKEOVER.md). Confirm the live studio revision before relying on the snapshot. Explain any differences. If offline, identify the snapshot as offline and flag what still needs verification.
3. Return the seven-part report in Vietnamese with evidence and wait for the owner to approve it. This approval covers understanding of the project only. Follow the latest request for further work.

## Which copy to use

| Copy | Purpose |
|---|---|
| [studio/jax-series at 98faa53537e131ca3015b75ac59c7e74d63a7ef0](https://github.com/18032010thanh-stack/jaxstory/tree/98faa53537e131ca3015b75ac59c7e74d63a7ef0) | All tracked files from the studio branch, including hidden workflow files. Check the [live branch](https://github.com/18032010thanh-stack/jaxstory/tree/studio/jax-series) for later decisions. |
| [main at abc8858a8b07549bd776fa5288bf66007d35a7aa](https://github.com/18032010thanh-stack/jaxstory/blob/abc8858a8b07549bd776fa5288bf66007d35a7aa/START_HERE.md) | Only START_HERE.md comes from main. The separate Blender worker is outside the series. |
| [EP05 V2 record](studio/episodes/ep05.json) | The render and MP4 delivery each have their own commit. See [review evidence](studio/history/ep05_v2/README.md) and [user feedback addressed](HANDOFF.md#ep05-v2-review-notes). Pushing to render/studio starts a build. |
| Local extras | This guide, [offline asset browser](JAX-Studio-Assets.html) and [file checksums](SHA256SUMS.txt). The archive commit is distinct from the studio source revision. |

## Find the evidence

- [Instructions](AGENTS.md) · [Approved videos and review link](HANDOFF.md) · [Creative rules](studio/series.json) · [Production overview](README.md)
- [Scene workflow](studio/SCENES.md) · [Active request](studio/build.json) · [Build trigger](.github/workflows/scenes.yml) · [Timing history](studio/history/SCENE_RUNS.md)
- [Episode files](studio/episodes/) · [EP05 timeline](studio/episodes/ep05.scenes.json) · [Asset uses](studio/episodes/ep05.usage.json) · [Sources and licenses](studio/library/ep05/README.md)
- [Asset guide](studio/LIBRARY.md) · [Motion gallery](studio/library/motion/README.md) · [Known issues](studio/history/incidents/README.md) · [Fixes](studio/history/quality.md) · [Optional n8n example](studio/automation/README.md)

Open JAX-Studio-Assets.html in a browser to search 265 entries with 95 embedded previews offline. Links to GitHub require internet. For an integrity check, run `sha256sum -c SHA256SUMS.txt` in the extracted folder on Linux.

This is a source and documentation snapshot. The MP4 masters and external audio archives remain linked from HANDOFF.md. Git history, Actions caches, credentials and private chats are excluded. Use a fresh checkout of the studio branch for future work.
