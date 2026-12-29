"""Render the packed house with Blender 4.3.2. No animation."""

from pathlib import Path
import sys, bpy as b

s = b.context.scene
out = Path(b.data.filepath).parent
assert all(i.packed_file for i in b.data.images if i.users and i.source == "FILE")
assert len([o for o in s.objects if "slot" in o]) == 12
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lighting

args = sys.argv[sys.argv.index("--") + 1 :]
small = args[0] == "check"
if small:
    args = args[1:]
s.cycles.samples = 3 if small else 7
s.cycles.use_denoising = not small
s.cycles.max_bounces = 2 if small else 4
for n in args:
    lighting.set_room(s, n not in ("Living", "Conspiracy"))
    s.camera = b.data.objects[n]
    plan = n == "Plan"
    b.data.collections["02 Roof"].hide_render = plan
    for obj in b.data.collections["14 Lighting"].objects:
        if obj.type == "MESH":
            obj.hide_render = plan
    s.render.resolution_percentage = 50 if small else 70
    s.render.resolution_x = 880 if plan else 768
    s.render.resolution_y = 1032 if plan else 432
    s.render.filepath = str(out / (n + ".png"))
    b.ops.render.render(write_still=True)
