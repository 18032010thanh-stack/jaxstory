"""Short acting study using the existing JAX stage and cast."""
from pathlib import Path
import math
import sys
import zipfile

from mathutils import Quaternion, Vector

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import stage

FPS = 12
OUTPUT = ROOT / "out/chair-show"
stage.start()
bpy, scene, dad, camera = stage.b, stage.S, stage.A, stage.cam
scene.render.resolution_x = 768
scene.render.resolution_y = 432
scene.render.resolution_percentage = 100
scene.display.render_aa = 'FXAA'
scene.display.shading.background_type = 'WORLD'
scene.world.color = (0.36, 0.50, 0.52)
scene.render.image_settings.file_format = 'PNG'

stage.part(None, (0, 0, -.3), (190, 190, .6), 'b2cbba', name='Rehearsal floor')
dad.location = (-3.1, .65, 0)
dad.rotation_euler.z = math.radians(38)
dad["Face"] = 0

jax = stage.actor('Jax', (-6.3, -.48, 2.16), .72, 'normal', 'jax', 'jax/body.png')
sister = stage.actor('Baby', (3.85, -.7, 1.35), .45, 'normal',
                     'rosa', None, 'e58f53', 'f8e3ab')
brother = stage.actor('Brother', (6.35, .1, 1.95), .65, 'normal',
                      'ben', 'ziggy.png', '2c4255', '201d28')
jax.rotation_euler.z = math.radians(8)
sister.rotation_euler.z = math.radians(-18)
brother.rotation_euler.z = math.radians(-18)


def load_prop(archive, name, target_size, parent):
    bpy.ops.import_scene.gltf(filepath=str(archive.extract(name, OUTPUT / "assets")))
    imported = list(bpy.context.selected_objects)
    bpy.context.view_layer.update()
    original = next(obj for obj in imported if obj.type == 'MESH')
    geometry = original.data.copy()
    geometry.transform(original.matrix_world)
    for obj in imported:
        bpy.data.objects.remove(obj, do_unlink=True)
    minimum = Vector(tuple(min(v.co[i] for v in geometry.vertices) for i in range(3)))
    maximum = Vector(tuple(max(v.co[i] for v in geometry.vertices) for i in range(3)))
    origin = (maximum + minimum) / 2
    origin.z = minimum.z
    for vertex in geometry.vertices:
        vertex.co = tuple(
            (vertex.co[i] - origin[i]) * target_size[i] / (maximum[i] - minimum[i])
            for i in range(3)
        )
    obj = bpy.data.objects.new(Path(name).stem, geometry)
    stage.link(obj)
    obj.parent = parent
    return obj


base = stage.empty('Chair stack', (1, .95, 0))
middle = stage.empty('Middle chair', (0, 0, 1.70), base)
top = stage.empty('Top chair', (0, 0, 1.70), middle)
plate_low = stage.empty('Plate before cut', (0, -.25, 1.76), middle)
plate_high = stage.empty('Plate after cut', (0, -.25, 1.76), top)
with zipfile.ZipFile(ROOT / "en04/assets/kenney.zip") as assets:
    for parent, angle in [(base, 0), (middle, 156), (top, 12)]:
        chair = load_prop(assets, 'furniture/chairCushion.glb', (2.25, 2.2, 3.05), parent)
        chair.rotation_euler.z = math.radians(angle)
        chair.data.materials.clear()
        chair.data.materials.append(stage.color('357460' if parent != middle else 'c67b46'))
    for parent in (plate_low, plate_high):
        plate = load_prop(assets, 'food/plate.glb', (1.05, 1.05, .13), parent)
        plate.data.materials.clear()
        plate.data.materials.append(stage.color('fff4d4'))


def ease(time, start, duration):
    x = min(1.0, max(0.0, (time - start) / duration))
    return x * x * (3.0 - 2.0 * x)


def pose(name, x=0, y=0, z=0):
    bpy.data.objects[name].rotation_euler = tuple(map(math.radians, (x, y, z)))


def dad_head(x, y, z):
    bone = dad.pose.bones['Head']
    axis = bone.bone.matrix_local.to_quaternion()
    eye_line = (
        Quaternion((0, 0, 1), math.radians(z))
        @ Quaternion((0, 1, 0), math.radians(y))
        @ Quaternion((1, 0, 0), math.radians(x))
    )
    bone.rotation_mode = 'QUATERNION'
    bone.rotation_quaternion = axis.inverted() @ eye_line @ axis


def render(frame, path):
    time = frame / FPS
    camera.data.type = 'ORTHO'
    camera.data.ortho_scale = 18.1
    camera.location = (.15, -24.5, 9.2)
    camera.rotation_euler = (Vector((.15, 0, 3.35)) - camera.location).to_track_quat('-Z', 'Y').to_euler()

    enlarged = time >= 3
    for obj in top.children_recursive:
        if obj.type == 'MESH':
            obj.hide_render = not enlarged
    plate_low.children[0].hide_render = enlarged
    shake_time = time - 8.53
    shake = math.sin(19 * shake_time) * math.exp(-4.2 * shake_time) if shake_time > 0 else 0
    top.rotation_euler.y = math.radians(13 * shake)

    dad_head(-6 - 15 * ease(time, 3.1, .34), -13 * ease(time, 3.25, .37),
             19 + 8 * ease(time, 1.7, .32))

    lift = ease(time, 4.16, .29)
    expect = ease(time, 4.5, .24) - ease(time, 5.65, .28)
    pose('Baby Head', -11 - 22 * lift, 3 * expect, -22)
    sister.rotation_euler.x = math.radians(10 * expect)
    sister.location.y = -.7 - .14 * expect

    nod = ease(time, 7.12, .13) - ease(time, 7.29, .23)
    retreat = ease(time, 8.7, .32)
    pose('Brother Head', -12 + 22 * nod - 15 * retreat, 0, -26)
    brother.location.x = 6.35 + .52 * retreat
    brother.location.y = .1 + .41 * retreat
    brother.rotation_euler.x = math.radians(-9 * retreat)
    step = ease(time, 8.7, .13) - ease(time, 8.88, .13)
    pose('Brother Left Leg', 26 * step)
    pose('Brother Right Leg', -17 * step)
    pose('Jax Head', -15 * ease(time, 1.7, .3) - 10 * ease(time, 8.62, .15),
         0, 38 * ease(time, 1.7, .3) - 46 * ease(time, 9.1, .25))
    bpy.context.view_layer.update()
    path.parent.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


args = sys.argv[sys.argv.index('--') + 1:]
if args == ['preview']:
    for key in ('S01-027', 'S02-056', 'S03-096'):
        render(int(key.split('-')[1]), OUTPUT / f'{key}.png')
elif args == ['render']:
    for frame in range(FPS * 11):
        render(frame, OUTPUT / 'frames' / f'{frame:03}.png')
else:
    raise SystemExit("Expected preview or render")
