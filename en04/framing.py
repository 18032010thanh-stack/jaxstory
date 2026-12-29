"""Two acting marks for stills only. Do not add cast to either house master."""

import sys
from math import radians as r
from pathlib import Path
import bpy as b

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "pilot"))
import motion as m
from mathutils import Vector

out = root / "out/home"
args = sys.argv[sys.argv.index("--") + 1 :]
lift = args[0] == "tank-lift"
tank = lift or args[0] == "tank"
if tank:
    args.pop(0)
    m.init(False, "lab/Dad-Tank-V2.blend")
else:
    m.init(False)
home = root / "en04" if tank else out
out.mkdir(parents=True, exist_ok=True)
dad = m.A
floor_offset = dad.location.z if tank else 0.0
if tank:
    assert b.data.objects["Torso | sculpt"].active_material.name == "Honey"
    assert b.data.objects["Dad | charcoal stringer"].parent_bone == "Torso"
    print("Tank test, floor offset:", floor_offset)
dad.rotation_mode = "XYZ"
jax, head, left, right, play = m.hero(0, 0, 3.06, 1)
for mat in b.data.materials:
    if mat.use_nodes and (node := mat.node_tree.nodes.get("Principled BSDF")):
        node.inputs["Specular IOR Level"].default_value = 0.085
        if mat.name in ("Milk", "ffffff"):
            node.inputs["Emission Color"].default_value = (1, 1, 1, 1)
            node.inputs["Emission Strength"].default_value = 0.48
        if mat.name == "Honey":
            node.inputs[0].default_value = (0.88, 0.41, 0.135, 1)
        if mat.name == "Cocoa":
            node.inputs[0].default_value = (0.145, 0.035, 0.009, 1)
for im in b.data.images:
    if im.users and im.source == "FILE" and not im.packed_file:
        im.pack()
actors = [o for o in m.S.objects if o.type not in ("CAMERA", "LIGHT")]
with b.data.libraries.load(str(home / "JAX-EN04-Balanced.blend")) as (a, z):
    z.scenes = a.scenes
s = z.scenes[0]
cast = b.data.collections.new("Review actors")
s.collection.children.link(cast)
for actor in actors:
    cast.objects.link(actor)
# Isolated tank test. Keep the original lights and indirect ceiling bounce.
# The taller torso intersects the upward-facing area emitter at z=6.15.
if tank:
    receivers = b.data.collections.new("House only, no direct bounce on cast")
    for child in s.collection.children:
        if child != cast:
            receivers.children.link(child)
    for obj in s.collection.objects:
        receivers.objects.link(obj)
    for ob in s.objects:
        if ob.type == "LIGHT" and ob.name.startswith("Bounce"):
            ob.light_linking.receiver_collection = receivers
b.context.window.scene = s
b.context.view_layer.update()


# Framing tests exist only in this unsaved review scene. Master cameras stay untouched.
for name, eye, target, lens in [
    ("Conspiracy", (-15.9, 18.86, 6.24), (-16.75, 10.7, 5.58), 18.4),
    ("Lookout", (4.5, 4.25, 6.08), (14.68, 13.6, 5.19), 28),
    ("Reaction", (11.4, 10.7, 6.32), (15.38, 17, 7.22), 38),
]:
    cam = b.data.objects.new(name, b.data.cameras.new(name))
    cast.objects.link(cam)
    if lift and name == "Conspiracy":
        # Raise only the temporary test camera's aim for the longer legs.
        target = Vector(target) + Vector((0, 0, 0.78))
    cam.location = eye
    cam.rotation_euler = (
        (Vector(target) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    )
    cam.data.lens = lens
# The old dog stays in the original and recolored files pending the animated asset.
for o in s.objects["EN04.Biscuit"].children_recursive:
    o.hide_render = True


def mark(n):
    if n == "Conspiracy":
        # Jax looks up, Dad leans toward the plan. Front of living room.
        dad.location = (-19.5, 11.55, 0.14)
        dad.rotation_euler.z = r(153)
        m.face(2)
        m.rot("Head", 26, -6, -9)
        m.rot("Left Arm", -11, 14)
        m.rot("Right Arm", -27, -12)
        jax.location = (-13.8, 12.15, 3.12)
        jax.rotation_euler.z = r(-145)
        head.rotation_euler = (r(-28), r(-6), r(17))
        left.rotation_euler = (r(-10), r(6), 0)
        right.rotation_euler = (r(-102), r(-14), 0)
        play(0.85, 0.8, 0.7, 0, 0.55)
    else:
        dad.location = (15.7, 17.4, 0.06)
        dad.rotation_euler.z = r(-25)
        m.face(2 if n != "Reaction" else 1)
        m.rot("Head", 23 if n != "Reaction" else 8, 5, 9)
        m.rot("Left Arm", -17, 4)
        m.rot("Right Arm", -32, -16)
        jax.location = (13.45, 8.83, 3.06)
        jax.rotation_euler.z = r(-120)
        head.rotation_euler = (r(-22), r(5), r(-7))
        left.rotation_euler = (r(-86), r(9), 0)
        right.rotation_euler = (r(-13), r(-7), 0)
        play(-0.93, 0.9, 0.72, 0, 0.7)
    dad.location.z += floor_offset
    s.camera = s.objects[n]
    b.context.view_layer.update()


sys.path.insert(0, str(Path(__file__).resolve().parent))
import lighting

draft = args[0] == "check"
s.cycles.samples = 3 if draft else 12
s.cycles.max_bounces = 2 if draft else 4
s.cycles.use_denoising = not draft
s.render.resolution_percentage = 50 if draft else 100
s.render.resolution_x, s.render.resolution_y = 1152, 648
for n in args[int(draft) :]:
    lighting.set_room(s, n != "Conspiracy")
    mark(n)
    suffix = "-Lift" if lift else "-Tank" if tank else ""
    s.render.filepath = str(out / (n + suffix + ".png"))
    b.ops.render.render(write_still=True, scene=s.name)
