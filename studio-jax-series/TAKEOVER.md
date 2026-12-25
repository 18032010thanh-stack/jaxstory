# First response in a new Jax Studio handoff

The user wants to review what you understood before any work starts. Apply this once per new handoff. A routine follow-up in the same approved session does not require a new report.

## Read before acting

Use read-only inspection of the current GitHub repository. Verify the repository name, branch and actual commit SHA. Read AGENTS.md, HANDOFF.md, CODEX_PROMPT.txt, studio/series.json and studio/SCENES.md at that revision. Cross-check the live files below. If you cannot access the correct branch, say exactly what is unavailable. Never invent evidence or infer the current project from a default-branch example.

## Send one copyable report in Vietnamese

In your own words, write a compact numbered report. Give a file path and a specific key, function, section or line for each finding. Use the actual values you read. Do not paste this checklist or simply say you understand.

1. Identify the repository and source commit. Explain the distinct roles of main, studio/jax-series and render/studio. Inspect .github/workflows/scenes.yml and explain what would trigger a build.
2. List approved versions, the next episode and what is still unspecified. Inspect studio/build.json. Explain what would be built if someone pushed now and why that may differ from the requested next episode.
3. Explain the story format, language, cast and wardrobe locks, how subscriber goals work, and how to stage entrances and exits. Separate recurring rules from one-off details. Explain where new story beats may be combined, how much time can be added and the limit on the complete film.
4. Describe the physical tap, lower Subscribe overlay, TV/phone timing, click recording, reveal and music. Cross-check studio/library/subscribe.py and the active renderer and mixer. Resolve any conflict with old episode examples.
5. Show how you would reuse a room and how your decision changes if only its sofa is needed elsewhere. Identify a real prop and its use history. Explain how to check a new asset and register it for reuse.
6. Explain the cheapest safe response to an audio edit, a title change and a one-shot camera change. Check studio/produce.py and studio/scene_build.py. Mention cache misses, review scope, free compute, and delivery boundaries.
7. State what you still cannot verify, any conflicts with exact sources, the smallest question needed to resolve each, and the first action you would take after approval. If nothing is unclear, say so. Original episodes need no reference upload. Distinguish the brief from an order to render.

## Stop for review

End by asking the user to review your understanding. They may forward the report to another assistant and return with corrections. Until the user explicitly approves your understanding, do not edit files, generate assets, push, start workflows, render, publish or begin episode production. An uploaded reference alone does not approve the report. If corrected, recheck the cited evidence, send the corrected report and wait. After approval, follow the user's actual brief. From EP05, begin with an original premise when asked to create a story.
