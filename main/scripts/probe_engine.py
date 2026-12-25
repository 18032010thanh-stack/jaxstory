"""Run inside Blender with -- /path/to/town-story-engine-main. No rendering."""
import json
import sys
from pathlib import Path
import bpy

root = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
sys.path[:0] = [str(root / name) for name in
                ("bounce/core", "bounce/camera", "bounce/tools", "blender")]
import anim
import shots
import shot_check
import rbx_import

bpy.ops.wm.read_factory_settings(use_empty=True)
rig = rbx_import.import_avatar(str(root / "assets/avatars_classic/jax"), "jax")
assert len(rig["parts"]) == 6 and "Head" in rig["joints"]
assert all(min(im.size)>0 for im in bpy.data.images if im.source=="FILE")
scene = anim.Scene("Jax", duration=2)
actor = scene.actor("jax")
actor.key(0, {"head.nod": 0}).key(.5, {"head.nod": 12}).key(1.5, {"head.nod": 0})
for f, face in [(0, "neutral"), (18, "worried"), (40, "sad")]:
    image = bpy.data.images.load(str(root / "assets/generated/faces" / (face+".png")))
    assert min(image.size)>0
    actor.face(f/30, face)
shots.shot(scene, 0, actor, size="medium", move="push", amount=.05)
data = scene.bake(30)
json.dumps(data,allow_nan=False)
frames = data["frames"]
assert len(frames)==60 and data["fps"]==30
assert [frames[f]["actors"]["jax"]["face"] for f in (17,18,39,40)] == ["neutral","worried","worried","sad"]
assert frames[0]["actors"]["jax"]["joints"]!=frames[20]["actors"]["jax"]["joints"]
assert frames[0]["cam"]!=frames[59]["cam"]
assert scene.cuts and scene.cuts[0][1].info["subjects"]
assert not scene.collisions(fps=30)
issues=shot_check.check(scene,fps=30)
assert not issues, issues
scene.actor("overlap",avatar="jax")
assert scene.collisions(fps=30), "Expected collision not detected"
print("PASS: Jax R6, 60 frames, timed faces, animated camera, framing and collision control")
