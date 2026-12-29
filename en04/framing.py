"""Two acting marks for stills only. Do not add cast to either house master."""

import sys
from math import radians as r
from pathlib import Path
import bpy as b

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "pilot"))
import motion as m
import stage as st

out = root / "out/home"
m.init(False)
dad = m.A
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
with b.data.libraries.load(str(out / "JAX-EN04-Light.blend")) as (a, z):
    z.scenes = a.scenes
s = z.scenes[0]
cast = b.data.collections.new("Review actors")
s.collection.children.link(cast)
for actor in actors:
    cast.objects.link(actor)
b.context.window.scene = s
b.context.view_layer.update()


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
    s.camera = s.objects[n]
    b.context.view_layer.update()


args = sys.argv[sys.argv.index("--") + 1 :]
draft = args[0] == "check"
s.cycles.samples = 3 if draft else 12
s.cycles.max_bounces = 2 if draft else 4
s.cycles.use_denoising = not draft
s.render.resolution_percentage = 50 if draft else 100
s.render.resolution_x, s.render.resolution_y = 1152, 648
for n in args[int(draft) :]:
    mark(n)
    s.render.filepath = str(out / (n + ".png"))
    b.ops.render.render(write_still=True, scene=s.name)
