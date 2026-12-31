# Jax Family shared Redhead donor recipe

Use the exact already approved character, not a visual guess. This directory contains code and immutable public GitHub references only. It does not contain raw source images, protected face textures, a packed donor, any source video, or a finished style proof. Nothing in this recipe renders an image.

Inputs: owner-designated `jax-family` commit `b4cb036572b96b840bb7bb04b553ddd0688717d7` (exact C6 native actor transport, approved Teacher50/Redhead wardrobe and shader implementation); official project donor commit `80a4d152e7f34c38513b5b0d8279552b41dc468f` (canonical Misc archive). All inputs are verified by exact Git blob SHA and byte count from `inputs.json`. The native extraction then verifies approved C6 SHA, original rig donor identity and the existing character look fingerprint. Only this actor's 15 objects survive. Exact approved wardrobe recipe index 11 is applied, not a replacement jacket. Canonical numbered Misc slot 18 rehydration is checked against the authorized raster digest. The rig's child placement, rest transforms, scale, raw hair and skin geometry remain. The result contains no classroom, camera, lights or episode action. Do not call `recast()` for this extraction; assign this actor to the source protagonist in the new episode contract exactly once.

```sh
python3 batch/common_cast/prepare_redhead.py /authorized/private/fresh-redhead
```

Requires Blender 4.3.2, Python/Pillow/NumPy, Zstd, and DejaVu Sans Bold. Optional `--verified-local-inputs` accepts a repo-shaped cache of exactly the same verified input blobs. Output: packed `Redhead_JaxFamily_Donor.blend` and inventory JSON; do not commit the packed file or face archive, and do not attach it to a public artifact or log. Actual native open/evaluation, asset verification and private actor authoring may be done before render. Production Blender image rendering is only on root-verified, free authorized GitHub Actions. QA must still inspect actual genuine motion and render, and source role correspondence. This recipe does not establish licensing beyond the authorized project use or independently verify a release for redistribution.

## GitHub-only rendered cast witness

Root must allocate a real authorized free standard Ubuntu runner. Provision exact official Blender 4.3.2 (Linux x64), xz/zstd, Python Pillow/NumPy and DejaVu Sans Bold, then run:

```sh
python3 batch/common_cast/prepare_redhead.py "$RUNNER_TEMP/private-redhead" \
  --blender "$BLENDER"
"$BLENDER" --background --disable-autoexec --threads 4 \
  "$RUNNER_TEMP/private-redhead/Redhead_JaxFamily_Donor.blend" \
  --python-exit-code 1 --python batch/common_cast/witness_redhead.py -- \
  "$RUNNER_TEMP/redhead-witness" --render
```

The official Linux binary artifact is `blender-4.3.2-linux-x64.tar.xz` under `https://download.blender.org/release/Blender4.3/`; use the corresponding checksum in the official 4.3.2 release checksum file and verify before extraction. The job must set no provider variables artificially. Upload only from `redhead-witness`: three native-resolution PNGs and their non-sensitive receipt. Never upload `private-redhead` or its prep intermediates. This is not source story approval or an episode render. The default without `--render` opens the actual donor, evaluates cast and camera bounds and only writes the receipt, so it can be used privately for non-render validation.

### Rear wardrobe regression JFX-RH-REAR-01

Actual first provider witness run 52999889606 exposed the frontal projection on the anatomical rear. The project key is frontal; no approved prior rear was found. The rear surfaces use a genuine closed red-black jacket panel and sewn denim patch pockets. The exact authorized front files (including necklace) and side shading, original rig and pivot placement, UVs, skin and hair are unchanged. The small material only mask selects positive object-local Y true surface normals on the rear torso and back of the jeans. Review a new genuine GitHub witness before locking episode wardrobes. See `rear-regression.json`.
