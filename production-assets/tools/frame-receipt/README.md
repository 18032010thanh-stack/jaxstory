# Portable per-frame receipt helper

Small optional integrity tool from the owner's shared production efficiency workflow. It records actual PNG file SHA-256, decoded RGB SHA-256, native ordinal and dimensions, separately for raw or composed output. It does **not** create frames, prove source timing, validate rigs, or grant QA/pass. It never falsely treats a matching hash as source performance approval.

Each job supplies an exact immutable scene lock JSON (source clock, revision/pin, native/recipe and asset dependencies, engine/device/settings/seed, frame mapping) and inclusive range. The tool binds exact lock bytes and filename pattern in the receipt. Write a new receipt per verified chunk/revision; absent, corrupt, modified or unrecorded frames cannot count as verified. Identical adjacent image bytes can be a genuine hold; ordinals must still be unique. Preserve the original raw/composite receipts separately and store the verified receipt with the authorized immutable checkpoint.

Example:
```
python frame_receipt.py record --lock scene.lock.json --folder raw --first 400 --last 415 --kind raw --receipt receipt-0400-0415.json
python frame_receipt.py verify --lock scene.lock.json --folder raw --first 400 --last 415 --kind raw --receipt receipt-0400-0415.json
```
Requires Python 3 and Pillow (no network needed). Use --allow-partial only when recording actually present verified output files; verification reports unrecorded separately. A true resume additionally requires same exact native/world dependencies and original source PTS. Current physical/rig/visual full scene checks are separate and mandatory. The tool does not change the files and does not overwrite existing receipts. Store them in a durable authorized location, not only ephemeral work storage.
