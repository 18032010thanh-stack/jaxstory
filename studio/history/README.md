# Render history

| Film | Frames | End-to-end time | Picture step | GitHub Actions |
|---|---:|---:|---:|---|
| EP01 V1 | 1168 | 5m 03s | 4m 07s | [51160011397](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51160011397) |
| EP01 V2 | 1168 | 9m 09s | 8m 34s | [51164787634](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51164787634) |
| EP01 V3 | 1168 | 5m 10s | 4m 11s | [51172597563](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51172597563) |
| EP02 Preview 1 | 38 | 1m 01s | 10s | [51193282126](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51193282126) |
| EP02 Preview 2 | 38 | 47s | 11s | [51193655795](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51193655795) |
| EP02 Full HD | 743 | 3m 07s | 2m 11s | [51193971298](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51193971298) |

EP01 exports were picture-only jobs. The EP02 full job includes music, encoding, muxing, full decode, raw frame checks and upload. The first predicted EP02 check was 219s after dispatch. Completion was 32s earlier. The new baseline for a comparable 743-frame job is 216 seconds. Sample jobs and audio-only tasks are excluded from full predictions.

[Run data](runs.json) · [Fixes and screenshots](quality.md) · [EP02 contact sheet](ep02/review.jpg) · [Frame report](ep02/frames.json) · [Mix levels](ep02/loudness.txt) · [Channel metrics template](channel.csv)

## Dual-display revision

[Review render](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51333195298) exposed a prompt covering the phone. [Final render](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51334183292) moved the prompt above the screen. [Frame 659](ep02_v2/check_659.jpg) and [frame 660](ep02_v2/check_660.jpg) verify a direct transition. See runs.json for current measured times.
