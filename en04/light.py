"""Derive the EN04 working set from the saved family house, preserving world transforms."""
import json
import math
from pathlib import Path
from collections import Counter
import bpy as b
from mathutils import Vector

s = b.context.scene
out = Path(b.data.filepath).parent
assert Path(b.data.filepath).name == "JAX-Family-Home.blend"
b.context.view_layer.update()
original = {o.name: o.matrix_world.copy() for o in s.objects}
assets = [o for o in s.objects if "asset" in o]
living = {"rugRectangle", "loungeSofaLong", "cabinetTelevision", "televisionModern"}
builtins = {"kitchenCabinetDrawer", "kitchenCabinet", "kitchenStove", "kitchenSink",
            "hoodModern", "kitchenCabinetUpperDouble", "kitchenFridgeLarge"}


def needed(o):
    group = o.users_collection[0].name[:2]
    return (group == "05" or o["asset"] in builtins | {"doorwayFront", "animal-dog"}
            or (group == "07" and o["asset"] in living)
            or (group == "14" and o.location.z < 10))


before = len(assets)
remove = {part for root in assets if not needed(root) for part in [root, *root.children_recursive]}
b.data.batch_remove(ids=list(remove))
b.data.orphans_purge(do_recursive=True)
b.context.view_layer.update()
for o in s.objects:
    assert o.matrix_world == original[o.name], o.name
kept = Counter(o["asset"] for o in s.objects if "asset" in o)
assert all(kept[k] == 1 for k in living)
assert kept["cookie"] == 12 and kept["animal-dog"] == 1 and kept["plate-rectangle"] == 1
assert all(i.packed_file for i in b.data.images if i.users and i.source == "FILE")

# Static envelope for each character with arms down. Axis-aligned sidesteps.
# Includes the dog at its mark. Floors and flush rugs are walkable.
boxes = []
for obj in s.objects:
    if obj.type != "MESH" or obj.hide_render:
        continue
    x, y, z = zip(*(obj.matrix_world @ Vector(v) for v in obj.bound_box))
    if max(z) > 0.12:
        boxes.append((obj.name, min(x), max(x), min(y), max(y), min(z)))


def sweep(path, half_x, half_y, height):
    samples = 0
    for (x, y), (u, v) in zip(path, path[1:]):
        n = math.ceil(math.hypot(u-x, v-y)/0.08)
        for i in range(n + 1):
            a, c = x+(u-x)*i/n, y+(v-y)*i/n
            for name, left, right, front, back, base in boxes:
                if base < height and left < a+half_x and right > a-half_x and front < c+half_y and back > c-half_y:
                    raise ValueError((name, a, c, left, right, front, back, base))
            samples += 1
    return {"points": path, "samples": samples, "half_width": half_x, "half_depth": half_y, "height": height}


report = {"full": before, "light": sum(kept.values()), "retained_objects": len(s.objects),
          "assets": kept, "Dad": sweep([(-16,14.3),(-6,14.3),(-3,17.4),(14.8,17.4)],3.35,1.6,9.05),
          "Jax": sweep([(-7.6,10),(1,2.8),(14.8,2.8),(14.8,8.9)],2.08,1.04,5.75)}
(out / "light.json").write_text(json.dumps(report, indent=2) + "\n")
s["notes"] = "EN04 | working set. Restore furnishings only from JAX-Family-Home.blend. See light.json for walk marks."
b.context.preferences.filepaths.save_version = 0
b.ops.wm.save_as_mainfile(filepath=str(out / "JAX-EN04-Light.blend"), compress=True)
print("EN04", report)
