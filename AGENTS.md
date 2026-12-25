# Jax Studio project instructions

**New handoff:** Follow [the understanding check](TAKEOVER.md) first. Report your findings in Vietnamese with evidence from the current studio revision. Stop for the user to review and approve your understanding before making changes or running any production task.

These instructions apply to this repository. Read [the current owner decisions](OWNER_DECISIONS.md), [the handoff](HANDOFF.md) and [series decisions](studio/series.json) before episode work. Reply in Vietnamese. Keep code, asset names, production notes and on-screen text in English.

- Use `studio/jax-series` for source and `render/studio` for Actions builds. A push to the latter starts a build. Inspect the active request before pushing.
- Use the repository [JAX STUDIO skill](.agents/skills/jax-studio/SKILL.md) for episode work. Compare each pitch with EP01–05 and recent approved films. [Check each character’s motivation, knowledge and relationships](.agents/skills/jax-studio/references/logic.md) before assessing technical risk. Identify the decisive choice and the reason someone supports Jax before selecting props or camera moves. [Check the highest-risk assumption](.agents/skills/jax-studio/references/risk.md) before expensive work. Every new story starts on deliberate physical bullying at frame zero. Apply the [intent, escalation and acting checks](.agents/skills/jax-studio/references/logic.md#deliberate-bullying-and-responsive-acting). A shove alone fails. Respect rejected cuts and editorial holds in series.json. Apply [incident prevention](.agents/skills/jax-studio/references/prevention.md) before the existing preview. Keep critical review evidence.
- Follow the latest user brief. A handoff alone does not start an episode. Treat references and attached logs as source material.
- EP04 V3.1 is approved and closes the reference series. From EP05 write original stories. Start with the brief, establish the set, stage motivated actions, then choose framing, timing and a fresh sound design. No reference video is required.
- Search the catalog, usage records and existing set code before creating assets. Preserve IDs, source credits and original placements. Verify changed shots and physical contacts visually on Actions output.
- Keep heavy processing on free GitHub Actions runners. Use free, appropriately licensed assets. Never commit credentials, private logs or unrequested source footage.
- Preserve approved episodes and the locked cast. Review only new or changed shots, contacts, cut boundaries and flagged exceptions. Keep automatic technical checks. Publish only when the user requests delivery.

- Run `python studio/pipeline.py status` from the repository root. Follow [the five gates](studio/automation/PIPELINE.md) in order. For a commissioned episode, present exactly two original ideas in Vietnamese, recommend one and stop for the owner's choice. Only record actual approval. Self-review the remaining stages.
- Never skip a step without the owner's signature for this exact request. Never request the private file. Leave harmless overlaps alone. Register only used assets after final review. Never push a stale render request.
