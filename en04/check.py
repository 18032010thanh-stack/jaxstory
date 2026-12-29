"""Check EN04 deliverables in the repository or in an Actions build directory."""
import bpy as b
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from pathlib import Path
import json

root = Path(b.data.filepath).parent
report = json.loads((root / 'light.json').read_text())


def check(count):
    b.context.view_layer.update()
    assert all(i.packed_file for i in b.data.images if i.users and i.source == 'FILE')
    objects = b.context.scene.objects
    assert sum('asset' in o for o in objects) == count
    return {o.name: o.matrix_world.copy() for o in objects}


first = check(report['full'])
b.ops.wm.open_mainfile(filepath=str(root/'JAX-EN04-Light.blend'), load_ui=False, use_scripts=False)
second = check(report['light'])
assert all(first[name] == mat for name, mat in second.items())
print('Reopened, packed & checked', len(second), 'transforms vs', len(first))

# Proposed positions only. Rigged action needs a separate contact and occlusion pass.
scene = b.context.scene
cam = b.data.objects['Security']
for name, point in [('Dad mouth', (14.8,16.6,7.55)), ('Dad head', (14.8,17.4,8.93)),
                    ('Jax', (14.8,8.9,5.4)), ('Biscuit', (7.78,6.14,1.5)),
                    ('Cookie11', (15.38,13.07,4.1))]:
    x, y, z = world_to_camera_view(scene, cam, Vector(point))
    assert 0 < x < 1 and 0 < y < 1 and z > 0, name
    v = Vector(point) - cam.location
    hit = scene.ray_cast(b.context.evaluated_depsgraph_get(), cam.location,
                         v.normalized(), distance=v.length)
    if name == 'Biscuit':
        assert hit[0] and hit[4].parent.name == 'EN04.Biscuit'
    else:
        assert not hit[0], (name, hit[4])
    print('Security view', name, round(x, 3), round(y, 3))
