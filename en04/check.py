"""Check EN04 deliverables in the repository or in an Actions build directory."""

import bpy as b
from pathlib import Path
import json

root = Path(b.data.filepath).parent
report = json.loads((root / "light.json").read_text())


def check(count):
    b.context.view_layer.update()
    assert all(i.packed_file for i in b.data.images if i.users and i.source == "FILE")
    objects = b.context.scene.objects
    assert sum("asset" in o for o in objects) == count
    return {o.name: o.matrix_world.copy() for o in objects}


first = check(report["full"])
b.ops.wm.open_mainfile(
    filepath=str(root / "JAX-EN04-Light.blend"), load_ui=False, use_scripts=False
)
second = check(report["light"])
assert all(first[name] == mat for name, mat in second.items())
print("Reopened, packed & checked", len(second), "transforms vs", len(first))

assert "EN04.Biscuit" not in second
assert all(
    b.data.objects.get(name)
    for name in ["Conspiracy", "Lookout", "Reaction", "Security"]
)
