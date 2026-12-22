# Jax Studio

Short, dialogue-free 3D stories about subscribers. [Series decisions](studio/series.json) · [EP01](studio/episodes/ep01.json) · [EP02](studio/episodes/ep02.json) · [Production history](studio/history/runs.json) · [Visual fixes](studio/history/quality.md)

## Reuse

Start with an English action name. Catalog filenames, aliases and IDs all resolve to the same Python function or source asset. The underlying meshes and engine are shared with the approved EP01 build. There is no need to copy an animation between episodes.

```sh
python studio/catalog.py find phone
python studio/catalog.py resolve tap_channel
python studio/catalog.py check
python studio/selftest.py
```

Use the catalog rename command for an entry name change. It keeps the ID and the old name as an alias. For a source file move, update its source field and run the checks. [Examples and camera/prop references](studio/library/catalog) are mapped to zero-based frames. Character files remain subject to their creators' terms. See the [Town Story Engine license](jax_donut/Town-Story-Engine-LICENSE.txt) and [font notices](jax_donut/README.md).

## Picture and audio

EP02 uses 22 shots with an extra 90 frames before the interrupted party. [Scene logic](studio/episodes/ep02.py) and [audio cues](studio/mix.py) share a 30 fps clock. [Reusable movements](studio/library/actions.py) include press, pose, run, celebration and apology. [The party set](studio/library/party_room.py) owns the live counter, hat, goal and balloons.

All rendering, mixing and encoding run on GitHub Actions. The [workflow](.github/workflows/jax-10.yml) runs on pushes to the EP02 render branch that change its source or workflow. For a new episode, create a separate render branch and update branch, paths, output name and validation targets together. Use the render script's `--sample` option and omit muxing for an initial contact sheet. The full pass checks raw frames before graphics, rejects identical neighbors, probes the encoded streams and decodes the finished movie. Inspect the contact sheet manually as well.

The audio library reads the approved EP01 archives by commit and verifies their SHA-256 digests. The 65 named clips include extracted reactions, bells, taps and impacts. Some isolated clips can contain residual sound. Inspect any new combination before release. The continuous music excerpt starts 268 frames into the approved slowed stem. Only music uses the 0.82x rate.

**Music credit for the description**

Song: LXNGVX, Maestro Chives - Royalty Funk  
Music provided by NoCopyrightSounds  
Free Download/Stream: https://ncs.io/royaltyfunk  
Edit: 0.82x, lowered pitch.

## Timing

```sh
python studio/history/timing.py 743
python studio/history/timing.py 743 --refresh
python studio/history/monitor.py RUN_ID 743
```

The last two commands use a GitHub CLI login with read access. The estimate is the median of each comparable run's fixed overhead plus measured seconds per frame times the target count. The interval is a range of scaled observations, not a service guarantee. The monitor sleeps to the forecast, checks less frequently on slower runners, and saves completed history locally. Failed runs and preview samples are excluded from full-render forecasts. EP01 counts refer only to the Donut picture jobs. Audio and download workflows are separate. [Channel statistics](studio/history/channel.csv) remain empty until measured.
