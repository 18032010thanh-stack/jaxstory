"""Restore selected furniture from the original full house at the saved coordinates."""

import bpy as b
from pathlib import Path
import json

s = b.context.scene
out = Path(b.data.filepath).parent
assert Path(b.data.filepath).name == "JAX-Family-Home.blend"
with b.data.libraries.load(str(out / "JAX-EN04-Light.blend")) as (data, target):
    base = set(data.objects)

living = {
    "loungeChair",
    "lampRoundFloor",
    "speaker",
    "bookcaseOpen",
    "books",
    "plantSmall2",
}
kitchen = {
    "stoolBar",
    "kitchenCoffeeMachine",
    "pot-stew-lid",
    "kitchenMicrowave",
    "toaster",
    "mug",
    "cutting-board",
    "rollingPin",
}


def keep(o):
    key = o["asset"]
    group = o.users_collection[0].name[:2]
    if group == "07" and key in living:
        return key != "books" or o.location.y > 20
    if group == "04" and key in kitchen:
        return key != "mug" or o.location.y > 20
    return False


b.context.view_layer.update()
old = {o.name: o.matrix_world.copy() for o in s.objects}
missing = [o for o in s.objects if "asset" in o and o.name not in base]
extras = {o.name: o["asset"] for o in missing if keep(o)}
remove = {
    q for o in missing if o.name not in extras for q in [o, *o.children_recursive]
}
b.data.batch_remove(ids=list(remove))
b.data.orphans_purge(do_recursive=True)
b.context.view_layer.update()
assert base <= set(s.objects.keys())
assert all(o.matrix_world == old[o.name] for o in s.objects)
assert all(i.packed_file for i in b.data.images if i.users and i.source == "FILE")
assert not any(o.get("asset") in {"tableCoffee", "table"} for o in s.objects)
report = {
    "kept_base_objects": len(base),
    "added_roots": len(extras),
    "restored": extras,
}
(out / "balanced.json").write_text(json.dumps(report, indent=2) + "\n")
s["notes"] = "EN04 | Balanced. Original transform for all furniture. See balanced.json."
b.context.preferences.filepaths.save_version = 0
b.ops.wm.save_as_mainfile(filepath=str(out / "JAX-EN04-Balanced.blend"), compress=True)
print(report)
