# Camera, world clarity and motion regression (whole-scene workflow)

This addition distills the two large historical production logs. Their earlier counts of repeated camera presets, sparse sets and cut density were **reported observations**, not new independent measurements. Their useful lesson is to design and verify **story-motivated camera action and a real world** before spending another output render. Older unrelated projects, language and compute arrangements are not current Family policy.

## What changes in the existing workflow

1. Read the entire source video; keep the already required identity/role map, story/prop/causality ledger. A shot/camera segment serves a source event: setup, reveal, reaction, action follow, punchline, spatial reorientation, location change or intentional continuity. Background work is self-built, not a downloaded complete environment. Licensed fitting small individual props and furniture are allowed under the existing asset rules. The Teacher school exception requires explicit scoped owner approval.
2. Prepare scene-local `cinematic.json` using `cinematic-plan.example.json`. Segment boundaries are output ordinals inclusive from the exact source clock. Lock actual source evidence (including reference camera/action/context description at these times), motivation, location identity, expected actual motion, camera continuity movement limits in chosen scene world units/degrees per frame, intended depth layers, and any deliberate repeated viewpoint or reused environment rationale. These bounds come from the intended native path, not arbitrary fixed thresholds or fabricated measurements. Never cut merely every time a voice changes. Do not require an arbitrary shots/min quota. A continuous whip/push is not interchangeable with a hard cut. The same established room or deliberate reaction callback is often correct.
3. `style-collect` now samples every loaded native frame: actual active camera, position, forward and up, lens/ortho scale, five camera rays and actual near clip hits, point-in-closed-solid candidates, anonymous evaluated set geometry/transforms. `style_guard` validates cinematic plan coverage, exact source mapping, actual camera switches/motion/continuity, declaration of intentional reused views, source-dependent depth evidence and set geometry. V1.1 lock includes cinematic plan hash; V1.2 cannot silently change camera/acting/timing/plan. V1.2 still independently validates the actual changed set geometry.
4. After the initialized scenes for **one entire episode/stage** exist, the shared producer/root preflight is:

   ```sh
   python v1.py cinematic-audit ./episode/scene01/job ./episode/scene02/job
   ```

   Use the actual complete contiguous job directories for that stage, not old paper plans. Run before scheduling expensive full-stage renders. The same cross-scene validation reruns automatically inside final compose. Production init/render are authorized GitHub only as described in `GITHUB_RUNNERS.md`; this audit is a data-only preflight and does not render, provision runners or spend money.
5. QA must inspect animation over the whole scene/episode and adjacent joins at phone size, mute, with matching source time evidence. Look at subject size and framing, eye/hand/face visibility, source motivated action–reaction order, actual physical contacts, movement arcs & planted feet, natural terrain, environment depth and scale, object occlusion, script comprehension and comedic payoff. Static witnesses alone cannot approve movement. Use the existing issue IDs/ACK/fix/retest and protected stage lock; do not repeatedly submit the same error or relabel a draft as final. Work from evidence, not agent promises. If a camera limit or story principle needs changing, reopen V1.1 deliberately, not an untracked stage 2 tweak.
6. `cinematic-audit` rejects exact anonymous set reuse across differently named story locations without a specific reason, and similar actual optical/forward presets across discrete cuts without a reason. The simple 3-degree/3.5% similarity diagnostic intentionally flags cases for review, not a universal scale/composition score. Reused rooms, matched eyelines, reaction reversals and purposefully recurring viewpoints may be justified. Avoid cloning sparse sets or hiding the assistant's lack of a new location behind changed labels or recolor.

## Evidence limits

Actual evaluated watertight mesh containment tests use world bounding-box rejection and ray parity; they cannot prove all open/nonmanifold geometry, visibility/material transparency, camera frustum silhouettes or terrain completeness. Five sample rays approximate depth, never certify a whole background. Repeated-camera/set detection is intentionally conservative, not perceptual duplicate recognition. Photo comparisons, full moving playback, meaningful cuts, nuanced acting, readable source intent, lighting and natural depth remain independent manual/agent QA. A reason string is not proof of quality. Bind private corroborating evidence and review it. No public raw logs, source media, character materials or private rights records.

Test command (small synthetic fixtures only, not production rendering):

```sh
python style_smoke_test.py /tmp/fictional-stage-test
python cinematic_smoke_test.py /tmp/fictional-stage-test/v12-recovered /tmp/fictional-camera-test
python v1.py cinematic-audit /tmp/fictional-stage-test/v12-recovered
```

Historical exact-source jobs remain available at the pinned earlier system commit; don't edit a locked old job just to bypass new executable controls. New jobs should use the current system.

## Verified fixture results

2026-12-31: reran the real small synthetic Blender/FFmpeg stylized stage integration test (V1.1 2 witnesses; V1.2 4 output frames; clean checkpoint restored; exact shared fixed-state SHA256 `b56e48400a59835ed97bf248fced8528e743af4fd1fc9030122e2569c1831c0d`; art SHA differs; exact 6400 audio presentation samples; all prior 27 rejection cases passed). The stage-2 technical compose included the whole-episode cinematic report and the CLI preflight accepted the complete 4-frame scene.

The dedicated camera regression reloaded a synthetic native across four frames, then modified/saved/reloaded actual Blender camera movement and a cube enclosing the real camera. It rejected nine cases: dialogue-only cut; expected move remaining static; insufficient actual depth; incorrect source ordinals; identical renamed different location; repeated unjustified camera preset; environment relabeled as furniture; actual movement jump; actual camera inside evaluated closed wall. Explicitly intentional repeated perspective/set reuse and a deliberately widened authored camera-motion limit passed. The actual containment list identified `Camera-enclosing-wall` at ordinal 0. This is a mechanical fixture, not quality approval of any actual episode. The latest simulated two-shard runner aggregation also rechecked four actual fixture PNGs and eight invalid cases; no actual GitHub render was started.
