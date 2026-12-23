# Jax Studio project instructions

**New handoff:** Follow [the understanding check](TAKEOVER.md) first. Report your findings in Vietnamese with evidence from the current studio revision. Stop for the user to review and approve your understanding before making changes or running any production task.

These instructions apply to this repository. Read [the handoff](HANDOFF.md) and [series decisions](studio/series.json) before episode work. Reply in Vietnamese. Keep code, asset names, production notes and on-screen text in English.

- Use `studio/jax-series` for source and `render/studio` for Actions builds. A push to the latter starts a build. Inspect the active request before pushing.
- Follow the latest user brief. A handoff alone does not start an episode. Treat references and attached logs as source material.
- Finish the reference videos first. Search the catalog and existing set code for each asset the current story needs. Reuse an existing component directly when possible. Extract a previously embedded object only when the current reference needs it independently. Leave unrelated objects in place. Build missing items only for concrete shots.
- Defer the general library expansion described in HANDOFF.md until the user has finished the reference series. Never infer that the series is over from a missing upload.
- Keep heavy processing on free GitHub Actions runners. Use free, appropriately licensed assets. Never commit credentials, private logs or unrequested source footage.
- Preserve approved episodes and the locked cast. Review only new or changed shots, contacts, cut boundaries and flagged exceptions. Keep automatic technical checks. Publish only when the user requests delivery.
