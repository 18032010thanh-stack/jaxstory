# Selective rendering benchmark • EP03 V2.1

One 1,160-frame episode, 33 shots, 1080 × 1920, 30 fps. Measurements come from GitHub Actions on public Ubuntu runners. No test was published as a release. [Workflow times and attempts](SCENE_RUNS.md) · [SHA-256 checks and step data](scene_runs.json)

| Task | Build and verify | Complete workflow | Time saved vs cold |
|---|---:|---:|---:|
| [Full build, two workers](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51367445202) | 182.59 s | 232 s | — |
| [Change camera, EGL fallback](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51368305535) | 26.51 s | 102 s | 56.0% |
| [Restore camera, cached EGL](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51368715111) | 26.14 s | 48 s | 79.3% |
| [Change opening text](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51368921852) | 9.24 s | 39 s | 83.2% |
| [Lower one effect by 1 dB](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51369088947) | 4.50 s | 39 s | 83.2% |
| [Restore the original title and mix](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51369249606) | 8.02 s | 37 s | 84.1% |

The first camera change replaced frames 848–927 only. An EGL lookup miss triggered 44 seconds of fallback setup. Setting GLCONTEXT_LINUX_LIBEGL to libEGL.so.1 reduced the install step to 4 seconds on the return edit. Both renders took about 21.5 seconds for the same 80 frames. The previous [EP03 patch workflow](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51357291249) took 96 seconds and re-encoded every picture. The [earlier V2 full job](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51354422475) took 346 seconds. Those historical jobs use different encoding settings. The new numbers include setup, queues, validation and artifact transfer, excluding planning, editing source, public publishing and chat. These are individual observations, not guaranteed future turnaround.

## Correctness evidence

Each run logs a digest per encoded shot, a digest of the concatenated H.264 stream and a digest of the mixed FLAC. The camera edit preserved all 32 other streams and the mix. Restoring the camera reproduced all 33 streams and the mix. Replacing the title recomposed 53 frames from clean plates. The audio edit changed the mix but zero video bytes. Restoring both reproduced the full build hashes. The approved public V2.1 release remains untouched. Its historical encoding is not the comparison target.

[Rebased template playback](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51368840299) matched source frames 904, 20 and 930 at new timeline locations 56, 100 and 135. [Targeted preview and library tests](https://github.com/18032010thanh-stack/jaxstory/actions/runs/51369357535) checked the selected cut without another full export.

Reproduce the comparisons from the recorded metrics:

```sh
python studio/history/verify_edits.py 51367445202 51368305535 51368715111 51368921852 51369088947 51369249606
```

A cancelled slow package install and two failed dependency trials are visible in the ledger. The failed trials identified missing PulseAudio and BLAS library paths. Runtime verification now probes FFmpeg, ffprobe and EGL before rendering. Expired caches can increase elapsed time. The auto mode rebuilds missing dependencies, and strict modes reject unintended extra work.
