# Five agents, four episodes: operational status ledger

This extends the existing GitHub runner/stage system without adding a second QA bureaucracy. Audience-facing content is English; conversation with the owner is Vietnamese.

## Four supplied videos

- Root verifies each actual source, assigns A1–A4 one stable episode ID each; A5 is independent QA across the four. No imaginary episode and no overloaded duplicate work. Root tracks source/cast locks, shared standards, actual runner capacity and ownership.
- A1–A4 each own source understanding, V1.1 cast/Redhead role mapping, wardrobe, acting and cinematic camera. A5 reviews actual evidence; Root checks risk-critical evidence, resolves disputes and allocates runners. Only after the current episode/scene's V1.1 lock passes, proceed to its V1.2 art/set/props/lighting improvements. Other episodes can advance independently; no artificial cross-episode barrier. Do not invent missing material decisions.
- V1.2 final checks the same locked cast, motion, camera and timing, new physical contact/occlusion/continuity. Production render uses verified free authorized GitHub Actions runners only, with exact non-overlapping jobs/shards and receipt aggregation as in GITHUB_RUNNERS.md. Do not infer capacity or render on cloud. QA and Root inspect whole actual output; English voice/subtitles, authorized sound, no code-generated music/SFX.
- If an agent is waiting on a runner or QA, allow preparation of independent next work or assign a bounded support job with explicit owner/lease. Do not let two agents edit one native job. Review independence remains: A5 does not become the producer of what A5 approves. When finished, an agent may rest, or accept a clear new task; no automatic new episode.

## State changes recorded by Root

Keep one live `agent-status.json` per batch from the example (in private durable checkpoint storage, not public if it contains private data). Each actual state transition updates timestamp UTC, agent ID, episode, scene, stage, assigned task, verified checkpoint, blocker or next action. Use actual counts and provider evidence; never count planned/rendering frames as completed. Record the runner lifecycle separately, since a GitHub job can still run while an agent waits or rests.

| Agent state | Meaning |
|---|---|
| WORKING | Agent is actively doing a defined source/design/animation/fix/QA operation. |
| WAITING | Agent has a dependency (QA, runner, user input, artifact); specify blocker. |
| IDLE | No active assignment or process; can receive another bounded task. |
| COMPLETE | Assigned scope actually verified complete; evidence must identify exact output/review. |
| PAUSED | Reversible stop, durable checkpoint and resume prerequisites recorded; resume on authorized direction. |
| STOPPED | Terminated or cancelled; do not restart automatically. Stop/verify relevant runner jobs, preserve checkpoint and reason. |

Runner job state: NOT_STARTED, QUEUED, RUNNING, SUCCESS, FAILED, CANCELLED, or UNKNOWN. Only real provider results can establish a completed run. For a RUNNING row, use actual run/job ID and verified committed frame count rather than estimate. If an agent is IDLE or WAITING and the job is RUNNING, show both; do not claim the agent is actively working. If state cannot be verified record UNKNOWN instead of guessing. Report meaningful actual render/scene progress and blockers to the owner, not private internal reasoning or continuous empty updates. Root records an agent's idle, pause and stop even when no new video exists.

Every 20 minutes when production is active, Root asks each active agent for measured bottlenecks, collects asynchronously, tests a useful improvement without delaying a live runner, and notes any nonresponse or idle/terminated agent accurately. Reuse prior approved work only with exact identity and scope; checkpoints must be externally recoverable. Stop the progress monitor when all tasks have completed or production is explicitly stopped.
