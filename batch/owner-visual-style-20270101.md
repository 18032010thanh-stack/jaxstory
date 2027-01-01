# Owner visual correction — 2027-01-01

Applies to all four Jax Family episodes and their V1.1/V1.2 revisions. This supersedes earlier isolated lighting/shade approvals where the actual rendered picture is still darker or more realistic than its source.

## Target
- Bright, colorful stylized 3D cartoon/Roblox storytime aesthetic, not photorealism or moody cinematic grading.
- Match the source's visual color families and perceived brightness at equal story timestamps. Favor clear, clean diffuse materials, vivid accents, readable shadows, uncluttered shapes, and soft fill. Dark areas must not obscure a character's face, hands, or causal object. Avoid gray/brown dominance, excessive realistic roughness, harsh ceiling shadows and overexposed skin.
- Keep the exact approved character rigs, facial Misc system, clothing, role identity, established story, action timings, physical contact, and previously validated camera intent. A lighting/style fix must not regress them.
- Compare actual source and actual GitHub render at the same timestamp. Use per-shot semantic patches: face/skin, outfit, background wall/floor and story prop. Inspect sRGB luma, shadow floor, saturation and hue, and phone-size clarity. Initial screening: focal face/prop luma >= 0.80 of representative source, bright-source scene diffuse median approximately within 15/255, dark focal P10 >= 0.75 source, clipped focal highlights <2%, corresponding accent saturation around >= 0.75 source. These are review flags, not pixel-matching or permission to distort canonical colors.
- Render a small set of real representative witnesses first on authorized standard GitHub Actions. Producer and independent QA must approve visible source-compatible brightness and cartoon style before expensive whole-scene rerender; then verify the complete actual mute video. No local/cloud Blender render, no synthetic or mock proof.
- Preserve the honest previous motion verdicts: passing numerics or a previous still does not imply this new style passes. Never call a preview a final episode. Final 1080x1920 30fps remains required.
