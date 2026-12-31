# FAM03 replacement — Christmas slippers

This project owns the new replacement source only. The earlier wife/rival episode and its one-off casting decision are **not** part of this branch. Head of family production system inspected: `b4cb036572b96b840bb7bb04b553ddd0688717d7`.

Status: **native scene preparation, not a final or a render**. Source reviewed over all 39.35 seconds. Picture timing: 2361×60 fps input frames mapped to 1181×30 fps output frames; final the constant-30-fps picture duration extends by 1/60 s. Follow `production-v1-system/STYLIZED_STAGES.md`, the approved family casting guard, and independent A5 QA before applying V1.2 art-only work. Refuses cloud/local rendering; the set script is Blender native scene creation/save only.
 
- `slipper_motion.json`: locked narrative, role relationships, exact time regions and draft physical targets.
- `build_slippers.py`: fresh lounge-porch geography, closet setup, two minimal other façades, globe and 41 timed draft lenses.
- `asset-pins.json`: verified free mesh assets and NASA credits; not raw films, facial textures or packed donors.

One-pass scene preparation instructions, not render commands:

```sh
blender -b --factory-startup -t 2 --disable-autoexec --python-exit-code 1 \
  -P build_slippers.py -- "$PWD/output/slippers-v11-sets.blend" /authorized/public-props/earth.png
```

Keep source pictures, audio, exact footage paths and attachments, private facial projections, and native casts containing them out of this public repository. Do not assume a set screenshot, native reopen, or GitHub done status implies an approved performance. The planned first evidence is an actual owner-approved GitHub Actions run, visual contact/causal checks at the listed times, phone-size mute playback and correction evidence.

## Authorized Vietnamese batch

This episode uses the explicitly approved `owner_vi_batch_20261231` policy on the shared current batch. Translated Vietnamese script, SRT, and timestamped VO draft are in `dialogue/`. Original spoken English is replaced only when an approved Vietnamese voice and verified usable original BGM/SFX are available. All raw original media remain private.

`prepare_episode.py` hydrates valid authorized donors and six pinned props and creates the native episode draft (no rendering). It expects a **new** working directory, reviewed Redhead rear-r3 donor with its inventory, exact Mom/Brother original Slipper Cast E, muscular Dad donor, and original Misc directory. Draft camera and recovery script remain editable. Run actual independent stage QA and GitHub admission before render.

Do not reconstitute a prior set. No protected raw facial material, old audio pack, raw source footage, or raw sound is in this checkpoint.
