# GitHub Actions measurements

Elapsed time includes queue, runner setup, validation, cache and artifact uploads. It excludes writing code and chat time. All tests run at 1080 × 1920 and 30 fps unless marked preview.

| Run | Mode | 3D frames | Overlay only | Reused | Picture s | Build s | Workflow s |
|---|---|---:|---:|---:|---:|---:|---:|
| [51357291249](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51357291249) | legacy-patch | 80 | – | 1080 | 20 | – | 96 |
| [51366598721](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51366598721) | cancelled | – | – | – | – | – | 318 |
| [51367012329](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51367012329) | failure | – | – | – | – | – | 32 |
| [51367254307](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51367254307) | failure | – | – | – | – | – | 25 |
| [51367445202](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51367445202) | full | 1160 | 0 | 0 | 175.31 | 182.59 | 232 |

The legacy patch reused source frames but re-encoded the entire picture. Scene builds copy unchanged H.264 streams. Failed and cancelled attempts are excluded from estimates.

[Build and segment hashes](scene_runs.json) · [How to use scenes](../SCENES.md)
