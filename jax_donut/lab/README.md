# JAX Next · CPU lab

Branch based on viet/diem-v3 at 203def8. The original cast, engine and V3 release stay untouched.
Run from jax_donut on standard public ubuntu-24.04 GitHub Actions workers only. No paid services.

## Inputs and boundaries

The Blocky skeleton and 30 face images are supplied privately by the owner. Source is Roblox Starter Rigs by Softy and Paribes, HD faces by SoftGB. Do not redistribute these assets, upload a .blend, store a decryption key in Git or include the worker temp folder in artifacts. The rig package is available at https://softgb.gumroad.com/l/robloxstarterrigs.

Each job creates a fresh receiving key and publishes only its public part. After verifying the trusted branch, commit and run, use transfer.py send with the run-part ID, published public key hex and local directory containing both ZIPs. The sender stages only an authenticated encrypted envelope on a temporary lab-inbox branch. Delete the temporary reference after receipt. No addon or script from the ZIP runs. The receiver discards its private key, checks the expected rig digest, and loads the blend with scripts disabled. Re-runs require a new delivery.

## Tests

1. Compare 30 HD textures on the original Jax against mapped V1 expressions. Use fixed frontal camera. Keep the hair mesh, UVs, original body and proportions. Do not move hair to reveal the eyes.
2. Track the turn, run, loss of balance, palm landing and two-handed lift in a side view. Compare the same motion projected onto rigid limbs and articulated FK. No physics simulation is implied.
3. Cut the action into a 300-frame 9:16 sequence. Same set, lens, cuts and timing. No audio. Each worker renders both versions sequentially. The five film segments are concatenated without resampling.

Classic uses the existing renderer and cast, with a leg adapter for the asymmetric gait. Next uses the supplied Blocky armature with JAX meshes and new weights. The harness mutes legacy constraints and drivers on the in-memory copies, sets FK poses on the armature and uses native Blender interpolation. The motion script solves the shared grip. It does not stretch the arm bones. Use the contact sheets to review hands, clothing and foot placement.

## Measurement

benchmark.json contains frame wall times for CPU rendering, including pixel retrieval (PNG round trip on Blender). Setup and encoder time are outside the timer. The sum of five segment timers is computational time across parallel runners, not elapsed Actions time. Counts use o200k_base for UTF-8 Python source. Both versions consume the same direction and timing script. Serialized key data is a separate experiment and is not a measure of billed chat tokens.

## Repeating the study

To avoid accidental rerenders, the full matrix starts only on changes to jax_donut/lab/REQUEST on viet/jax-next-lab. Use a new commit when repeating the test. For each job on the verified run ignore old attempts, look for the public-PART-HEX artifact from that job, then from the repository root run the following with the matching values.

    python jax_donut/lab/transfer.py send RUNID-PART HEX /private/input-directory

Use fresh keys for every attempt. The release workflow is separate and tied to the specific approved experiment. The branch supports full rendering without relying on past artifacts. The initial comparison reused unchanged segments from run 52243970631 in run 52244482522. Segments 2, 3 and 7 were recomputed for both renderers after adjustments to the landing reaction and camera.

## Three-way CPU test on viet/jax-hybrid-lab

Changing lab/TRIAL under jax_donut starts hybrid.yml. The same private delivery applies to each of parts 1 through 5. Check the SHA before supplying inputs. Each stock runner processes 60 frames using all three backends in fresh processes, with order varied by part. For the report, point hybrid-report.yml to the successful input run. The release job is separate and pins the verified commit and proof.

All backends read the same motion.py, beat.py and town.py. The combined path uses the same two Blender armatures as Cycles. For each frame it updates the pose, reads evaluated meshes, refreshes dynamic vertex buffers and submits JAX draw commands. The static set, indices and UVs stay cached. HD images use the same unmodified face coordinates. No frames from older releases are used.

Times are sums across five workers. Each total includes five fresh setups, not pip installation, movie encoding, pose hashing or orchestration. The split between pose evaluation, transfer and draw in the combined path is measured at the Python call boundaries. GPU driver work in Mesa may finish at readback. Comparing these figures with a different run, renderer preset, resolution or physical GPU requires a new measurement.
