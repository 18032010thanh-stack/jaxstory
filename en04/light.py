"""Derive the EN04 working set from the saved family house, preserving world transforms."""

import json
from pathlib import Path
from collections import Counter
import bpy as b

s = b.context.scene
out = Path(b.data.filepath).parent
assert Path(b.data.filepath).name == "JAX-Family-Home.blend"
b.context.view_layer.update()
original = {o.name: o.matrix_world.copy() for o in s.objects}
assets = [o for o in s.objects if "asset" in o]
living = {"rugRectangle", "loungeSofaLong", "cabinetTelevision", "televisionModern"}
builtins = {
    "kitchenCabinetDrawer",
    "kitchenCabinet",
    "kitchenStove",
    "kitchenSink",
    "hoodModern",
    "kitchenCabinetUpperDouble",
    "kitchenFridgeLarge",
}


def needed(o):
    group = o.users_collection[0].name[:2]
    return (
        group == "05"
        or o["asset"] in builtins | {"doorwayFront"}
        or (group == "07" and o["asset"] in living)
    )


before = len(assets)
remove = {
    part
    for root in assets
    if not needed(root)
    for part in [root, *root.children_recursive]
}
b.data.batch_remove(ids=list(remove))
b.data.orphans_purge(do_recursive=True)
b.context.view_layer.update()
for o in s.objects:
    assert o.matrix_world == original[o.name], o.name
kept = Counter(o["asset"] for o in s.objects if "asset" in o)
assert all(kept[k] == 1 for k in living)
assert kept["cookie"] == 12 and kept["animal-dog"] == 0 and kept["plate-rectangle"] == 1
assert all(i.packed_file for i in b.data.images if i.users and i.source == "FILE")

# Camera and story beats govern placement. No simulated walking gate.
report = {
    "full": before,
    "light": sum(kept.values()),
    "retained_objects": len(s.objects),
    "assets": kept,
    "pet_mark": [7.78, 6.14, 0.02],
    "pet_status": "awaiting supplied rig",
}
(out / "light.json").write_text(json.dumps(report, indent=2) + "\n")
s["notes"] = (
    "EN04 | working set. Restore furnishings only from JAX-Family-Home.blend. See light.json for pet mark."
)
b.context.preferences.filepaths.save_version = 0
b.ops.wm.save_as_mainfile(filepath=str(out / "JAX-EN04-Light.blend"), compress=True)
print("EN04", report)
