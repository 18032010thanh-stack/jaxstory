# GitHub Actions measurements

[EP03 benchmark and correctness evidence](EP03_BENCHMARK.md)

Elapsed time includes queue, runner setup, validation, cache and artifact uploads. It excludes writing code and chat time. All tests run at 1080 × 1920 and 30 fps unless marked preview.

| Run | Mode | 3D frames | Overlay only | Reused | Picture s | Build s | Workflow s |
|---|---|---:|---:|---:|---:|---:|---:|
| [51357291249](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51357291249) | legacy-patch | 80 | – | 1080 | 20 | – | 96 |
| [51366598721](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51366598721) | cancelled | – | – | – | – | – | 318 |
| [51367012329](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51367012329) | failure | – | – | – | – | – | 32 |
| [51367254307](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51367254307) | failure | – | – | – | – | – | 25 |
| [51367445202](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51367445202) | full | 1160 | 0 | 0 | 175.31 | 182.59 | 232 |
| [51368305535](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51368305535) | scenes | 80 | 0 | 1080 | 21.45 | 26.51 | 102 |
| [51368715111](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51368715111) | scenes | 80 | 0 | 1080 | 21.52 | 26.14 | 48 |
| [51368921852](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51368921852) | overlay | 0 | 53 | 1107 | 4.35 | 9.24 | 39 |
| [51369088947](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51369088947) | audio | 0 | 0 | 1160 | 0.0 | 4.5 | 39 |
| [51369249606](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51369249606) | overlay | 0 | 53 | 1107 | 3.46 | 8.02 | 37 |
| [51380228852](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51380228852) | preview | 80 | – | – | 12.07 | – | 36 |
| [51380741580](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51380741580) | preview | 141 | – | – | 24.56 | – | 43 |
| [51381027014](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51381027014) | failure | – | – | – | – | – | 228 |
| [51381912047](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51381912047) | full | 1140 | 0 | 0 | 232.58 | 239.85 | 265 |
| [51386815912](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51386815912) | preview | 74 | – | – | 8.55 | – | 37 |
| [51387418971](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51387418971) | preview | 147 | – | – | 31.7 | – | 50 |
| [51387886655](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51387886655) | preview | 97 | – | – | 24.73 | – | 48 |
| [51388252822](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51388252822) | full | 1140 | 0 | 0 | 193.07 | 199.41 | 216 |
| [51393101200](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51393101200) | preview | 78 | – | – | 8.93 | – | 27 |
| [51393862050](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51393862050) | preview | 77 | – | – | 21.31 | – | 43 |
| [51394177683](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51394177683) | preview | 45 | – | – | 11.46 | – | 30 |
| [51394470130](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51394470130) | full | 1110 | 0 | 0 | 222.97 | 229.64 | 254 |
| [51398388758](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51398388758) | preview | 57 | – | – | 10.99 | – | 47 |
| [51398704207](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51398704207) | full | 1110 | 0 | 0 | 186.11 | 191.95 | 217 |
| [51406282801](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51406282801) | preview | 19 | – | – | 5.38 | – | 23 |
| [51406650026](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51406650026) | preview | 65 | – | – | 20.21 | – | 40 |
| [51407046461](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51407046461) | preview | 96 | – | – | 34.82 | – | 57 |
| [51407443800](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51407443800) | preview | 112 | – | – | 33.77 | – | 50 |
| [51407851149](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51407851149) | preview | 73 | – | – | 17.77 | – | 31 |
| [51408105389](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51408105389) | full | 1116 | 0 | 0 | 167.97 | 173.43 | 191 |
| [51413787918](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51413787918) | preview | 23 | – | – | 7.47 | – | 35 |
| [51414175880](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51414175880) | preview | 45 | – | – | 20.4 | – | 37 |
| [51414508320](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51414508320) | preview | 73 | – | – | 17.4 | – | 54 |
| [51414889965](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51414889965) | preview | 53 | – | – | 13.67 | – | 41 |
| [51415166398](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51415166398) | preview | 51 | – | – | 20.73 | – | 36 |
| [51415437075](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51415437075) | preview | 61 | – | – | 18.62 | – | 53 |
| [51415704948](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51415704948) | full | 1116 | 0 | 0 | 179.89 | 186.01 | 205 |
| [51423833339](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51423833339) | preview | 133 | – | – | 33.2 | – | 49 |
| [51424221885](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51424221885) | preview | 47 | – | – | 12.32 | – | 49 |
| [51424442831](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51424442831) | full | 1116 | 0 | 0 | 270.94 | 278.81 | 297 |
| [51607912221](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51607912221) | preview | 93 | – | – | 12.19 | – | 30 |
| [51608263182](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51608263182) | preview | 93 | – | – | 12.69 | – | 42 |
| [51608508587](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51608508587) | preview | 93 | – | – | 12.69 | – | 27 |
| [51608685641](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51608685641) | failure | – | – | – | – | – | 19 |
| [51608845437](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51608845437) | full | 1170 | 0 | 0 | 209.2 | 217.67 | 241 |
| [51673938405](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51673938405) | preview | 3 | – | – | 2.71 | – | 22 |
| [51674136764](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51674136764) | preview | 3 | – | – | 2.78 | – | 30 |
| [51674299239](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51674299239) | preview | 3 | – | – | 3.3 | – | 22 |
| [51674413794](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51674413794) | preview | 3 | – | – | 3.17 | – | 20 |
| [51675923432](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51675923432) | preview | 128 | – | – | 19.95 | – | 46 |
| [51676176443](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51676176443) | preview | 128 | – | – | 23.33 | – | 43 |
| [51676381755](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51676381755) | preview | 128 | – | – | 28.54 | – | 48 |
| [51676562871](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51676562871) | full | 1170 | 0 | 0 | 134.62 | 142.42 | 177 |

The legacy patch reused source frames but re-encoded the entire picture. Scene builds copy unchanged H.264 streams. Failed and cancelled attempts are excluded from estimates.

[Build and segment hashes](scene_runs.json) · [How to use scenes](../SCENES.md)
