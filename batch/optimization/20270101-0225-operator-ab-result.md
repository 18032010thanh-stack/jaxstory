# Actual synthetic Blender operator diagnostic — 02:25 ICT

GitHub Actions [completed run](https://github.com/18032010thanh-stack/jaxstory/actions/runs/53024723299), artifact 18353459057. One standard lane, original public synthetic primitives only, 16 frames at 96×160, zero production frames. Exact provider archive was independently verified.

- First pair: still 6.113571 s, animation 5.268016 s; 13.83% wall reduction.
- Reverse pair: animation 5.282037 s, still 5.271583 s; animation 0.20% slower.
- Median wall reduction 6.82%, below predeclared 20% threshold; second pair below the 15% threshold.
- All decoded RGB across all four runs exact; official receipts and decoded muted MP4 picture and 30 fps clock exact. Encoded PNG file bytes were not all identical.

**Decision: retain the existing verified still operator.** No second synthetic experiment just to seek a favorable result, no production change. This result does not establish full-resolution scene speed. Parallel independent coherent scopes and source visibility preflight remain the useful optimizations.
