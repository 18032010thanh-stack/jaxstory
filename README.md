# Jax Story render worker

GitHub Actions → Blender render → Run workflow → smoke. A push to main changing the worker or workflow also runs a 30-frame calibration. This renders a new, asset-free moving meter in Cycles CPU at 270 × 480. Expect a silent H.264 video, a PNG and a stream report in a two-day artifact. Treat this as a pipeline check only.

## Production boundary

Only use silent, preview and final in a **private** repo with cleared assets. Use a trusted standalone Blender 4.3 scene at input/shot.blend and, except for the silent acting review, separately approved stereo PCM input/mix.wav in the checked-out revision. These paths are ignored by default to avoid publishing media. Supply them through an authorized private staging process before running. Never push these files to this public repo. No remote downloads of user assets or automatic publishing.

Start at Blender frame 1 (story frame 0), 30 fps, 2–1800 frames, packed still textures, active camera and baked keyframes. No external libraries, frame handlers, sequence editor, unbaked physics or Python drivers. Provide exactly 1600 stereo sample frames per picture at 48 kHz. Silent and preview use 540 × 960 and 8 samples. Final uses 1080 × 1920 and 24 samples. These are starting settings, not a quality guarantee. Measure short shots first. This worker runs one shot per job and does not resume partial jobs. Timeouts are 15/45/180 minutes. Verify visuals and sound separately before approving.

## Lightweight checks

Run from the repository root with Blender 4.3 and Python 3.11 or newer.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/render.py -- check
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/probe_engine.py -- /path/to/trusted/town-story-engine-main
```

The optional probe uses a local engine and actor supplied separately. It checks animation data, camera and collisions without rendering. No engine files, models, recordings or reference clips are distributed here.
