# Continue Jax Studio in Codex

Reply in Vietnamese. Keep production files and on-screen text in English. The [studio branch](https://github.com/18032010thanh-stack/jaxstory/tree/studio/jax-series) contains the series. The default branch hosts a separate Blender worker.

## First response

Follow [TAKEOVER.md](https://github.com/18032010thanh-stack/jaxstory/blob/studio/jax-series/TAKEOVER.md) on the studio branch. Inspect the project read-only and explain it in Vietnamese, with the actual commit, source evidence, uncertainties and proposed next action. The user will review your report before production.

## Load the current project

Use the latest `studio/jax-series` branch of `18032010thanh-stack/jaxstory`. In a new workspace with Git access:

```sh
git clone --single-branch --branch studio/jax-series https://github.com/18032010thanh-stack/jaxstory.git jax-studio
cd jax-studio
```

If the repository is already open, inspect its branch and working tree. Fetch the studio branch and use a separate worktree if necessary to preserve local changes. With the GitHub connector, read files at ref `studio/jax-series`.

1. Read [AGENTS.md](https://github.com/18032010thanh-stack/jaxstory/blob/studio/jax-series/AGENTS.md), [HANDOFF.md](https://github.com/18032010thanh-stack/jaxstory/blob/studio/jax-series/HANDOFF.md) and [CODEX_PROMPT.txt](https://github.com/18032010thanh-stack/jaxstory/blob/studio/jax-series/CODEX_PROMPT.txt).
2. Read [series.json](https://github.com/18032010thanh-stack/jaxstory/blob/studio/jax-series/studio/series.json) and [SCENES.md](https://github.com/18032010thanh-stack/jaxstory/blob/studio/jax-series/studio/SCENES.md). Use the current handoff for episode status, approved masters and asset reuse rules.
3. Complete the seven-part understanding report and stop. Wait for explicit user approval of that report before making changes or starting production, even if a reference is already attached. If access fails, identify the missing evidence and wait. A push to `render/studio` triggers a build.

The public repository can be read without credentials. Writing changes and launching GitHub Actions require an authorized GitHub connection. Keep private materials outside this public repository.
