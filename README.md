# Jax Studio

[Tiếp tục Bến Mây](https://github.com/18032010thanh-stack/jaxstory/blob/viet/ben-may-assets/CONTINUE.md) · [Bắt đầu](START_HERE.md) · [Prompt cho Codex](CODEX_PROMPT.txt) · [JAX tiếng Anh](https://github.com/18032010thanh-stack/jaxstory/tree/studio/jax-series)

## Jax Story · Public render worker

Keep this repository public. GitHub Actions → Blender render → Run workflow → phone. A push to main changing the worker, Sub-V2 displays or workflow also runs the phone test. All render jobs and artifacts here are public. Only use assets cleared for public redistribution.

## Phone UI

The default phone scene uses the supplied Sub-V2 Studio layout, profile, analytics cards, thumbnails and loading ring. Display textures are in assets/sub-v2. Jax is the channel name. Figures are fictional. The screen collection has native Blender keys at 30 fps. The red button opens at Blender frame 61, contact is at 77 and the example result appears at 103. These are one-based. On the story timeline subtract one. The silent 540 × 960 UI test is separate from the final story. The smoke option is a smaller moving-meter check.

## Shot inputs

Only add files approved for publication to public/shot.blend and public/mix.wav in the selected revision. Never commit original archives, raw recordings, reference videos, credentials or other private inputs. Keep those outside Git. A private input/ directory is ignored and is never read. The workflow never changes repository visibility or posts to YouTube.

For silent acting review, supply only a trusted self-contained Blender 4.3 scene at public/shot.blend. Preview and final also require a rights-cleared stereo PCM mix at public/mix.wav. Never commit a music track unless its license explicitly permits public redistribution in that form. Keep files below GitHub's file size limit. Do not use generated sounds or dialogue.

Use Blender frames 1..N (story frames 0..N-1), 30 fps, 2–1800 frames, packed textures, active camera and baked keyframes. No external libraries, handlers, sequence editor, unbaked physics or Python drivers. Provide exactly 1600 stereo sample frames per picture at 48 kHz. Silent and preview use 540 × 960 and 8 samples. Final uses 1080 × 1920 and 24 samples. Measure short shots first. One job renders one shot and does not resume partial jobs. Timeouts are 15/45/180 minutes for diagnostics, reviews and final respectively. Download artifacts within two days. Verify visuals and sound separately.

## Local checks without rendering

Run from the repository root with Blender 4.3, DejaVu Sans Bold and Python 3.11 or newer.

```sh
python3 -m unittest discover -s tests -v
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/render.py -- check
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/probe_engine.py -- /path/to/trusted/town-story-engine-main
```

The optional probe uses a local engine and actor supplied separately. It checks animation data, camera and collisions without rendering.
