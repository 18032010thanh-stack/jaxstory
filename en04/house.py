"""Family house | Blender 4.3 | build with bash run home."""

import sys, math, zipfile, tempfile, json, hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import environment as e
import stage as st
import bpy as b
from mathutils import Vector as V, Matrix as M
from math import radians as R

D = ROOT / "en04/assets"
out = ROOT / "out/home"
out.mkdir(exist_ok=True, parents=True)
b.ops.wm.read_factory_settings(use_empty=True)
S = b.context.scene
st.S = S
st.C = S.collection
st.cache = {}
st.mc = {}
S.world = b.data.worlds.new("Evening")
S.world.use_nodes = True
st.cam = b.data.objects.new("Set up", b.data.cameras.new("Camera"))
S.collection.objects.link(st.cam)
S.camera = st.cam
e.setup()
b.data.objects.remove(st.cam, do_unlink=True)
S.world.node_tree.nodes["Background"].inputs[1].default_value = 0.115
S.view_settings.view_transform = "AgX"
S.view_settings.look = "AgX - Medium High Contrast"
S.view_settings.exposure = 0.04
S.cycles.max_bounces = 3
S.cycles.samples = 12
S.cycles.use_denoising = False
S.render.resolution_percentage = 100
S.render.resolution_x = 960
S.render.resolution_y = 540
S.render.image_settings.file_format = "PNG"
S.unit_settings.system = "METRIC"
S.unit_settings.scale_length = 0.32
C = {}


def section(name):
    global col
    if name not in C:
        C[name] = b.data.collections.new(name)
        S.collection.children.link(C[name])
    col = C[name]


def place(o):
    col.objects.link(o)
    return o


def rgb(c):
    return st.color(c)


def satin(c):
    mat = rgb(c)
    mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.75
    return mat


def panel(p, d, color, name="Wall", turn=0):
    # Architectural surfaces only. All props are imported meshes.
    x, y, z = [v / 2 for v in d]
    m = b.data.meshes.new(name)
    m.from_pydata(
        [(a * x, h * y, k * z) for k in (-1, 1) for h in (-1, 1) for a in (-1, 1)],
        [],
        [
            (0, 2, 3, 1),
            (4, 5, 7, 6),
            (0, 1, 5, 4),
            (1, 3, 7, 5),
            (3, 2, 6, 7),
            (2, 0, 4, 6),
        ],
    )
    m.materials.append(rgb(color))
    o = place(b.data.objects.new(name, m))
    o.location = p
    o.rotation_euler.z = R(turn)
    return o


kit = {}
used = {}
source = json.loads((D / "sources.json").read_text())
assert (
    hashlib.sha256((D / "red_brick_03.jpg").read_bytes()).hexdigest()
    == source["red_brick_03.jpg"]["sha256"]
)
with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(D / "kenney.zip") as z:
    for file in z.namelist():
        data = z.read(file)
        assert (
            hashlib.sha1(("blob %d\0" % len(data)).encode() + data).hexdigest()
            == source["git_blobs"][file]
        )
        z.extract(file, tmp)
    for file in z.namelist():
        if not file.endswith(".glb"):
            continue
        key = Path(file).stem
        b.ops.import_scene.gltf(filepath=str(Path(tmp) / file), import_pack_images=True)
        objs = list(b.context.selected_objects)
        meshes = []
        for obj in objs:
            if obj.type != "MESH":
                continue
            geo = b.data.meshes.new_from_object(
                obj.evaluated_get(b.context.evaluated_depsgraph_get())
            )
            geo.transform(obj.matrix_world)
            meshes.append(geo)
        pts = [v.co[:] for geo in meshes for v in geo.vertices]
        lo = V(list(map(min, zip(*pts))))
        hi = V(list(map(max, zip(*pts))))
        for g in meshes:
            g.transform(M.Translation(-V(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))))
        kit[key] = (meshes, hi - lo, file)
        for obj in objs:
            b.data.objects.remove(obj, do_unlink=True)
        for i in b.data.images:
            if i.source == "FILE" and not i.packed_file:
                i.pack()
print("Imported", len(kit), flush=True)
# Kitchen cabinetry shares the palette of the live-action set references.
pal = {
    "metalDark": "20283a",
    "metalMedium": "78868a",
    "metal": "c7cdd0",
    "metalLight": "f6f2e4",
    "carpetWhite": "fff9e9",
    "carpet": "dd7749",
    "wood": "af6333",
    "woodDark": "784629",
    "carpetBlue": "397da2",
    "carpetDarker": "8b3c2b",
    "glass": "263f53",
    "plant": "519445",
    "lamp": e.bright("ffdd94", 3),
    "fur": "aa6a35",
}


def prop(n, x, y, z, w, d=None, h=None, a=0, paint=None, name=None, parent=None):
    meshes, size, file = kit[n]
    used[n] = used.get(n, 0) + 1
    root = place(b.data.objects.new(name or n, None))
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 0.11
    root.location = (x, y, z)
    root.rotation_euler.z = R(a)
    root.parent = parent
    root["source"] = file
    root["asset"] = n
    root.scale = (
        w / size.x,
        d / size.y if d else w / size.x,
        h / size.z if h else w / size.x,
    )
    for geo in meshes:
        o = place(b.data.objects.new(n + " mesh", geo))
        o.parent = root
        for slot in o.material_slots:
            if not slot.material:
                continue
            k = slot.material.name.split(".")[0]
            if k == "colormap":
                continue
            mat = (paint or {}).get(k, pal.get(k, "c6b799"))
            slot.link = "OBJECT"
            slot.material = satin(mat)
    return root


def light(x, y, z, power, width, c=(1, 0.81, 0.57), target=None):
    l = b.data.lights.new("Bounce", "AREA")
    l.shape = "DISK"
    l.size = width
    l.energy = power
    l.color = c
    o = place(b.data.objects.new("Soft light", l))
    o.location = (x, y, z)
    if target:
        o.rotation_euler = (
            (V(target) - V(o.location)).to_track_quat("-Z", "Y").to_euler()
        )


def camera(n, p, target, lens):
    c = b.data.cameras.new(n)
    o = place(b.data.objects.new(n, c))
    o.location = p
    o.rotation_euler = (V(target) - V(p)).to_track_quat("-Z", "Y").to_euler()
    c.lens = lens
    c.clip_end = 400
    return o


# R6 scale. Solid panels around openings, no doors painted on walls.
e.D = D
brick = e.texmat("red_brick_03", 8, (1.2, 0.82, 0.7), (0.015, 0.006, 0.003))
e.D = ROOT / "assets/environment"
# White joinery, warm ivory plaster and a bright blue evening sky.
timber = rgb("f4f9ff")
ceiling = rgb("fffefb")
wall = rgb("fff7eb")
e.oak = e.texmat("wooden_floor_02", 20, (1.2, 1.1, 1.0), (0.115, 0.048, 0.013))
night = e.bright("459ce3", 1.3)
# A simple horizon in the glazing, without staging a town outside.
nodes = night.node_tree.nodes
link = night.node_tree.links.new
z = nodes.new("ShaderNodeSeparateXYZ")
link(nodes.new("ShaderNodeNewGeometry").outputs["Position"], z.inputs[0])
t = nodes.new("ShaderNodeMath")
t.operation = "LESS_THAN"
t.inputs[1].default_value = 4.98
link(z.outputs[2], t.inputs[0])
mix = nodes.new("ShaderNodeMixRGB")
mix.inputs[1].default_value = (0.018, 0.304, 0.84, 1)
mix.inputs[2].default_value = (0.097, 0.42, 0.053, 1)
link(t.outputs[0], mix.inputs[0])
link(mix.outputs[0], nodes["Principled BSDF"].inputs["Emission Color"])
nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.008, 0.008, 0.008, 1)
H = 11.45
section("01 Shell")


def wallrun(ax, k, start, end, mat, openings=()):
    def put(l, r, bottom, top, c=mat, depth=0.4, label="Wall"):
        if r <= l:
            return
        mid = (l + r) / 2
        z = (bottom + top) / 2
        if ax == "X":
            panel((mid, k, z), (r - l, depth, top - bottom), c, label)
        else:
            panel((k, mid, z), (depth, r - l, top - bottom), c, label)

    last = start
    for mid, width, sill, top in openings:
        l = mid - width / 2
        r = mid + width / 2
        put(last, l, 0, H)
        put(l, r, top, H)
        if sill:
            put(l, r, 0, sill)
            put(l, r, sill, top, night, 0.09, "Dusk glazing")
            for g in (sill, top):
                put(l, r, g - 0.1, g + 0.1, timber, 0.61, "Sill")
            count = 2 if width > 4 else 1
            for j in range(count + 1):
                v = l + width * j / count
                put(v - 0.09, v + 0.09, sill, top, timber, 0.38, "Mullion")
            put(
                l,
                r,
                (top + sill) / 2 - 0.09,
                (top + sill) / 2 + 0.09,
                timber,
                0.38,
                "Transom",
            )
        last = r
    put(last, end, 0, H)


def win(x, w, sill=1.62):
    return (x, w, sill, 9.8)


def door(x, w=5):
    return (x, w, 0, 9.55)


wallrun(
    "X",
    0,
    -26,
    26,
    wall,
    [win(-16, 14, 0.68), door(-3, 6), win(10.2, 12), win(21.5, 5)],
)
wallrun("Y", 26, 0, 24, wall, [win(10, 10, 3.9)])
wallrun("X", 24, -26, -10, wall)
wallrun("X", 24, -3, 26, wall, [win(17.8, 2.98, 4.1)])
wallrun(
    "Y",
    -26,
    0,
    74,
    wall,
    [win(8, 10, 0.8), win(29, 5, 7.2), win(40, 7), win(52, 6), win(65, 8)],
)
wallrun("Y", -3, 24, 74, wall, [win(31, 10, 0.9), win(46, 12, 0.9), win(63, 14, 0.9)])
wallrun("X", 74, -26, -3, wall, [win(-7, 4)])
wallrun("Y", -10, 24, 74, wall, [door(29), door(39), door(52), door(63, 6)])
for y in (34, 47, 58):
    wallrun("X", y, -26, -10, wall)
for x, y, w, d in [(0, 12, 52, 24), (-14.5, 49, 23, 50)]:
    panel((x, y, -0.42), (w, d, 0.82), brick, "Plinth")
panel((-11, 12, -0.055), (30, 24, 0.11), e.oak, "Living oak")
panel((-14.5, 49, -0.055), (23, 50, 0.11), e.oak, "Gallery oak")


def tiles(x0, y0, n, m, w, d):
    for i in range(n):
        for j in range(m):
            panel(
                (x0 + (i + 0.5) * w, y0 + (j + 0.5) * d, 0.006),
                (w - 0.024, d - 0.024, 0.016),
                ["eee3ce", "e6dac2", "e4d7bc"][(i + 3 * j) % 3],
                "Stone",
            )


tiles(4, 0, 10, 11, 2.2, 24 / 11)
tiles(-26, 24, 8, 5, 2, 2)
panel((4, 12, 0.019), (0.11, 24, 0.04), "ac7421", "Threshold")
panel((-19, 22.9, 5.75), (10, 2, 11.5), wall, "Hearth wall")
for x in (-25.65, -9, 1.1, 25.6):
    panel((x, 0.18, H / 2), (0.54, 0.72, H), timber, "Post")
# Upper and lower courses and broad eaves tie the brick core to the timber wing.
for x, y, width in [
    (-17.72, 23.7, 15.3),
    (11.43, 23.72, 28.6),
    (-16, 0.24, 19.4),
    (12.8, 0.24, 25.6),
]:
    panel((x, y, 10.67), (width, 0.24, 0.74), timber, "High rail")
for n in [-25.8, 25.8]:
    panel((n, 12, 10.67), (0.32, 23.67, 0.74), timber, "High rail")
section("02 Roof")
for x, y, w, d in [(0, 12, 56, 28), (-14.5, 51, 27, 50)]:
    panel((x, y, H + 0.31), (w, d, 0.62), ceiling, "Soffit")
    panel((x, y, H + 0.72), (w + 0.14, d + 0.14, 0.22), "f5f7fc", "Flat roof")
    for v in (-1, 1):
        panel((x, y + v * d / 2, H + 0.27), (w, 0.22, 0.9), timber, "Fascia")
        panel((x + v * w / 2, y, H + 0.27), (0.22, d, 0.9), timber, "Fascia")
section("03 Entrance and doors")
prop("doorwayFront", -3, 0, 0, 6, 0.52, 9.55, 180, {"metalDark": "a06032"})
for y, width in [(29, 5), (39, 5), (52, 5), (63, 6)]:
    prop(
        "doorwayFront",
        -10,
        y,
        0,
        width,
        0.53,
        9.55,
        90,
        {"glass": "486151", "carpetWhite": "a96e45"},
    )
prop("coatRackStanding", 1.8, 1.68, 0, 2.37, 2.37, 6.3)
prop("rugDoormat", -3, 1.74, 0.03, 5.5, 2.5, 0.056)
section("04 Kitchen")
sage = {"wood": "69adcb", "woodDark": "79afc9", "metal": "ecdfca"}
upper = {"wood": "8bbdda", "woodDark": "92bed9", "metal": "bddded"}
for i, n in enumerate(
    [
        "kitchenCabinetDrawer",
        "kitchenCabinet",
        "kitchenStove",
        "kitchenCabinet",
        "kitchenSink",
        "kitchenCabinet",
        "kitchenCabinetDrawer",
    ]
):
    x = 5.8 + 3 * i
    prop(n, x, 22.2, 0.016, 2.99, 3, 3.62 if i == 4 else 3.3, paint=sage)
    if i != 4:
        prop(
            "hoodModern" if i == 2 else "kitchenCabinetUpperDouble",
            x,
            23,
            6.02,
            2.98,
            1.56,
            2.87,
            paint=upper,
        )
prop(
    "kitchenFridgeLarge",
    2.15,
    22,
    0.01,
    4.14,
    3.49,
    7.7,
    paint={"metalLight": "eef7ff", "metalMedium": "a4c6db"},
)
for x in [6.87, 14.8, 21.9]:
    light(x, 21.65, 5.91, 52, 1.7, (1, 0.63, 0.29), (x, 22.6, 3.76))
prop("kitchenCoffeeMachine", 5.76, 22.13, 3.316, 1.72, 1.87, 2.15)
prop("mug", 7, 21.34, 3.32, 0.6)
prop("toaster", 8.64, 22.25, 3.32, 1.58)
prop("pot-stew-lid", 11.7, 22.32, 3.32, 1.81)
prop("knife-block", 14.92, 22.56, 3.32, 1.26)
prop("plantSmall2", 17.73, 23.76, 4.20, 0.48, 0.35, 0.99)
prop("kitchenBlender", 23.9, 22.28, 3.32, 1.17, 1.12, 2.05)
prop("kitchenMicrowave", 20.88, 22.46, 3.32, 2.57, 1.86, 1.6)
prop("trashcan", 24.5, 18, 0.02, 1.44)
for i in range(4):
    prop(
        "kitchenCabinetDrawer", 10.5 + i * 3, 12.4, 0.015, 2.997, 3.98, 3.27, 180, sage
    )
panel((15, 12.4, 3.43), (12.55, 4.57, 0.33), "f0dfc6", "Island countertop")
prop("cutting-board", 19.16, 12.57, 3.595, 2.72, 2.18, 0.14, -8)
prop("rollingPin", 19.46, 12.36, 3.735, 2.29, 0.64, 0.48, -18)
prop("mug", 10.35, 12.61, 3.595, 0.94)
for x in (10.5, 19.5):
    prop("stoolBar", x, 9.09, 0.02, 1.99, 1.95, 3.2, 180, {"carpet": "d78a32"})
section("05 EN04 | tray, twelve removable treats")
tray = prop("plate-rectangle", 14.8, 12.17, 3.595, 5.72, 3.8, 0.245, name="EN04.Tray")
for i in range(12):
    obj = prop(
        "cookie",
        13.06 + i % 4 * 1.16,
        11.29 + i // 4 * 0.89,
        3.746,
        0.936,
        0.824,
        0.21,
        i * 39,
        name="EN04.Cookie.%02d" % (i + 1),
    )
    obj["slot"] = i + 1
    for piece in obj.children:
        for slot in piece.material_slots:
            if slot.material and slot.material.name.startswith("colormap"):
                slot.link = "OBJECT"
                slot.material = rgb("a9541b")
b.context.view_layer.update()
for o in list(col.objects):
    if "slot" in o:
        o.parent = tray
        o.matrix_parent_inverse = tray.matrix_world.inverted()
section("06 Dining")
prop("table", 1.68, 11.8, 0.03, 8.15, 4.1, 2.84, 90)
for sign in (-1, 1):
    for y in [8.96, 11.79, 14.59]:
        prop(
            "chairCushion",
            1.68 + sign * 3.04,
            y,
            0.02,
            1.98,
            1.87,
            3.78,
            -sign * 90,
            {"carpet": "42746a"},
        )
prop("plantSmall1", 1.64, 12, 2.87, 1.21)
prop("plate", 1.59, 9.95, 2.87, 1.91, 1.82, 0.16)
for x, y, k in [(1.36, 10, "apple"), (1.95, 9.85, "orange"), (1.59, 9.46, "pear")]:
    prop(k, x, y, 2.97, 0.58)
section("07 Living and library")
prop(
    "rugRectangle",
    -16,
    12,
    0.03,
    14.1,
    10.8,
    0.068,
    0,
    {"carpet": "dfad66", "carpetDarker": "fff0cc"},
)
prop("loungeSofaLong", -16.22, 7.75, 0.1, 10.7, 5.34, 4.25, 180, {"carpet": "819aae"})
prop("loungeChair", -23.2, 13.7, 0.015, 4.57, 3.86, 4.06, 69, {"carpet": "d79542"})
prop("tableCoffee", -16.2, 13.25, 0.1, 7, 3.77, 1.65)
prop("books", -17.63, 13.38, 1.75, 1.98, 1.4, 0.88, -8)
prop("cup-coffee", -14.3, 12.89, 1.75, 1.15)
prop("lampRoundFloor", -23.35, 6.3, 0.01, 1.96, 1.96, 7.11)
prop("pottedPlant", -10, 2.28, 0.04, 3.44, 3.44, 5.22)
prop("cabinetTelevision", -18.8, 20.37, 0.02, 9.85, 2.57, 2.28)
prop("televisionModern", -18.8, 20.32, 2.3, 6.21, 1.46, 4, paint={"metal": "1e2a43"})
for x in (-22.93, -14.67):
    prop("speaker", x, 20.29, 2.3, 1.06, 1, 2.64)


def library(x, y, width=3.8):
    prop("bookcaseOpen", x, y, 0, width, 1.88, 8.4)
    for i in range(3):
        for sign in (-1, 1):
            prop(
                "books" if (i, sign) != (2, 1) else "plantSmall2",
                x + sign * width * 0.204,
                y - 0.14,
                0.13 * 8.4 / 0.88 + i * 0.24 * 8.4 / 0.88,
                width * 0.37,
                1,
                1.72,
                0,
                {"plant": ["4e8a7a", "db6040", "daac4c"][i]},
            )


library(-12.04, 22.7, 3.7)
prop("plantSmall2", -24, 18.51, 0, 2.38, 2.38, 4.68)
section("08 Bath and laundry")
prop("bathtub", -23.86, 29, 0.02, 7.61, 3.54, 2.46, 90)
prop("bathroomSink", -19.41, 32.66, 0.02, 3.27, 2.07, 3.9)
prop("bathroomMirror", -19.41, 33.45, 4.21, 3.51, 0.57, 3.94)
prop("toilet", -19.24, 26.35, 0.02, 3.62, 2.29, 3.38, 180)
for x, n in [(-15.72, "washer"), (-12.37, "dryer")]:
    prop(n, x, 32.13, 0.02, 3.21, 3.05, 3.72)
    prop("bathroomCabinet", x, 33.02, 5, 3.15, 1.46, 3.47, paint=sage)
prop("rugDoormat", -19.98, 29, 0.04, 3.65, 1.98, 0.062, paint={"wood": "4f8980"})


def study(x, y):
    prop("desk", x, y, 0.02, 6.91, 2.64, 2.86, 180)
    prop("chairDesk", x, y + 2.34, 0.02, 2.3, 1.92, 3.86, 0)
    prop("computerScreen", x, y - 0.42, 2.88, 3.31, 1.01, 2.36, 180)
    prop("computerKeyboard", x, y + 0.68, 2.88, 2.35, 0.88, 0.19, 180)
    prop("computerMouse", x - 1.69, y + 0.7, 2.88, 0.45)
    prop("lampRoundTable", x + 2.61, y, 2.88, 1.14)


def night(x, y):
    prop("cabinetBedDrawer", x, y, 0.02, 2.47, 2.2, 2.21)
    prop("lampRoundTable", x, y, 2.23, 1.13)


def closet(x, y):
    prop("bookcaseClosedDoors", x, y, 0.02, 4.18, 2.09, 7.94, 180)


section("09 Jax and brother")
for x, c in [(-22.83, "1766b2"), (-14.19, "419084")]:
    prop("bedSingle", x, 42.88, 0.02, 4.71, 7.73, 3.02, paint={"carpet": c})
night(-18.59, 45.32)
study(-21.81, 35.56)
closet(-13.44, 35.38)
prop("rugRound", -18.53, 40.93, 0.03, 3.72, 3.72, 0.09, paint={"carpet": "e6a136"})
section("10 Little sister")
prop("bedSingle", -23.11, 53.53, 0.02, 4.5, 7.87, 2.8, paint={"carpet": "d86e72"})
prop("bear", -23.14, 54.4, 1.91, 1.69, 1.1, 1.88)
night(-19.21, 56.3)
library(-13.84, 56.68, 4.38)
prop("rugRound", -17.34, 51.8, 0.02, 5.4, 5.4, 0.073, paint={"carpet": "eb936e"})
closet(-13.23, 48.36)
section("11 Parents")
prop("bedDouble", -18.03, 68.39, 0.02, 9.37, 10.27, 3.34, paint={"carpet": "397679"})
for x in (-24.2, -11.93):
    night(x, 72.15)
closet(-12.87, 59.36)
closet(-17.11, 59.36)
prop("sideTableDrawers", -22.54, 59.37, 0.02, 5.4, 2.1, 2.86, 180)
prop("radio", -22.54, 59.37, 2.88, 2.34, 1.27, 1.63, 180)
section("12 Gallery")
for y in [25.8, 45.5, 56.22, 71.7]:
    prop("plantSmall1", -4.45, y, 0.03, 2.14, 2.14, 3.66)
prop("rugRectangle", -7.16, 49, 0.01, 23, 3, 0.07, 90, {"carpet": "93402a"})
section("13 Dog | optional")
# Park the old placeholder in the archive only. Actual animated pet pending.
dog = prop("animal-dog", 7.78, 6.14, 0.02, 2.15, a=31, name="EN04.Biscuit")
for obj in [dog, *dog.children_recursive]:
    obj.hide_render = obj.hide_viewport = True
prop("bowl", 6.35, 3.28, 0.02, 1.7, 1.65, 0.72, paint=None)
section("14 Lighting")
for x, y, w, p in [
    (-16, 11, 9, 950),
    (1, 12, 6, 690),
    (15, 11, 7, 1080),
    (15, 19, 6, 840),
    (-18, 29, 6, 660),
    (-18, 41, 7, 820),
    (-18, 52, 7, 620),
    (-18, 66, 7, 865),
    (-6.5, 33, 5, 470),
    (-6.5, 50, 5, 420),
    (-6, 67, 5, 510),
]:
    light(x, y, 10.56, p * 1.08, w * 1.35, (1, 0.91, 0.82))
for x in (10.9, 15, 19.1):
    prop("lampSquareCeiling", x, 12.48, 8.88, 1.26, 1.26, 2.57)
    light(x, 12.46, 8.54, 24, 1.52, (1, 0.70, 0.39))
for x, y in [
    (-16, 12),
    (1, 12),
    (-18, 29),
    (-18, 40),
    (-18, 52),
    (-18, 65),
    (-6, 31),
    (-6, 49),
    (-6, 66),
]:
    prop("lampSquareCeiling", x, y, 10.68, 1.56, 1.56, 0.77)
light(17, 1, 7, 1020, 9, (0.48, 0.71, 1), (14, 14, 4))
light(-23, 1, 6, 900, 9, (0.51, 0.7, 1), (-18, 14, 4))
light(14, 19.97, 5.67, 250, 4, (1, 0.69, 0.44), (14, 22, 4))
light(-23, 6.2, 6.45, 151, 1.9)
# Bounce off the ceiling and soft frontal fill keep the eyes legible.
for x in [-16, 0, 15]:
    light(x, 11.7, 7.05, 660, 11, (1, 0.965, 0.93), (x, 11.7, 12))
light(-15, 20.1, 7.3, 880, 10, (1, 0.94, 0.87), (-16, 8, 5.1))
light(6, 5, 7, 810, 9, (1, 0.94, 0.85), (16, 15, 5.1))
light(24, 9, 7, 740, 8, (0.86, 0.95, 1), (15, 15, 4.7))
section("15 Cameras")
cams = {}
for n, p, t, lens in [
    ("Kitchen", (12.3, 1.7, 6.25), (14.05, 16.4, 4.56), 24),
    ("Conspiracy", (-15.9, 18.86, 6.24), (-16.75, 10.7, 5.58), 18.4),
    ("Lookout", (4.5, 4.25, 6.08), (14.68, 13.6, 5.19), 28),
    ("Reaction", (11.4, 10.7, 6.32), (15.38, 17, 7.22), 38),
    ("Tray", (14.92, 6.75, 8.41), (14.8, 12.28, 3.81), 32),
    ("Living", (-6.1, 18.8, 5.6), (-17.8, 8.6, 4.36), 25),
    ("Hall", (-6.7, 32, 5), (-5, 10, 4), 27),
    ("Security", (24.86, 2, 10.35), (12.7, 12, 2.77), 20),
    ("Kids", (-11.26, 37.23, 6.61), (-19.7, 42.55, 3.0), 17),
    ("Parents", (-11.21, 61.6, 6.45), (-18.3, 68.2, 3.28), 21),
    ("Sister", (-10.75, 50.1, 6.4), (-20, 54, 3.29), 19),
    ("Bath", (-10.74, 26.4, 7.3), (-19.6, 30, 3.7), 19),
    ("Dog", (10.81, 1.3, 1.59), (7.76, 6.14, 1.41), 29),
    ("Plan", (0, 37, 120), (0, 37, 0), 30),
    ("Dining", (-7, 5.7, 6.81), (3, 12, 3.4), 24),
    ("Exterior", (62, 94, 43), (-8, 32, 1), 28),
]:
    cams[n] = camera(n, p, t, lens)
S.camera = cams["Kitchen"]
cams["Plan"].data.type = "ORTHO"
cams["Plan"].data.ortho_scale = 81
for area in b.context.screen.areas:
    if area.type == "VIEW_3D":
        space = area.spaces.active
        space.overlay.show_overlays = False
        space.region_3d.view_perspective = "CAMERA"
        space.shading.type = "SOLID"
        space.shading.color_type = "MATERIAL"
# Keep clear of walls and verify each cookie travels with its tray.
b.context.view_layer.update()
for obj in S.objects:
    if "slot" in obj:
        assert abs(obj.matrix_world.translation.z - 3.746) < 0.002
assert sum("source" in o and "asset" in o for o in S.objects) == sum(used.values())
S["notes"] = (
    "JAX Storytime • EN04 | select cameras under 15. Hide 02 Roof for plan. Standalone, packed textures."
)
S["source"] = (
    "Kenney CC0 / Poly Haven CC0 | see en04/assets/sources.json and assets/environment/manifest.json"
)
(out / "inventory.json").write_text(json.dumps(used, indent=2) + "\n")
assert len([o for o in S.objects if "slot" in o]) == 12
for i in b.data.images:
    if i.users and i.source == "FILE" and not i.packed_file:
        i.pack()
assert all(i.packed_file for i in b.data.images if i.users and i.source == "FILE")
b.context.preferences.filepaths.save_version = 0
b.ops.wm.save_as_mainfile(filepath=str(out / "JAX-Family-Home.blend"), compress=True)
print("READY", len(S.objects), len(used), sum(used.values()), flush=True)
