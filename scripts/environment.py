"""Storytime set builders. Call build_set(name) after initializing the rig."""

from pathlib import Path
import sys, random

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "assets/environment"
sys.path.insert(0, str(ROOT / "pilot"))
sys.path.insert(0, str(ROOT / "scripts"))
import motion as m
import stage as s
from stage import (
    b,
    part,
    mat,
    color,
    link,
    V,
    empty,
    oval,
    disc,
    rod,
    cos,
    sin,
    pi,
    pose,
    at,
)

NAMES = ("kitchen", "yard", "room")
rng = random.Random(4)


def box(p, d, c, pa=None, r=0.013):
    return part(pa, p, d, c, r)


def texmat(name, size, mult=(1, 1, 1), bias=(0, 0, 0)):
    c = mat(name, (1, 1, 1))
    n = c.node_tree.nodes
    l = c.node_tree.links.new
    src = n.new("ShaderNodeTexCoord")
    scale = n.new("ShaderNodeVectorMath")
    scale.operation = "SCALE"
    scale.inputs[3].default_value = 1 / size
    l(src.outputs["Object"], scale.inputs[0])
    i = n.new("ShaderNodeTexImage")
    i.image = b.data.images.load(str(D / (name + ".jpg")), check_existing=True)
    i.projection = "BOX"
    l(scale.outputs[0], i.inputs[0])
    a = n.new("ShaderNodeVectorMath")
    a.operation = "MULTIPLY_ADD"
    l(i.outputs[0], a.inputs[0])
    a.inputs[1].default_value = mult
    a.inputs[2].default_value = bias
    l(a.outputs[0], n.get("Principled BSDF").inputs[0])
    return c


def bright(k, a):
    c = color(k)
    p = c.node_tree.nodes.get("Principled BSDF")
    p.inputs["Emission Color"].default_value = c.diffuse_color
    p.inputs["Emission Strength"].default_value = a
    return c


def lamp(loc, pow, w, col=(1, 0.86, 0.65), at=(0, 0, 3), kind="AREA"):
    d = b.data.lights.new("light", kind)
    d.energy = pow
    d.color = col
    if kind == "AREA":
        d.shape = "DISK"
        d.size = w
    elif kind == "SUN":
        d.angle = w
    else:
        d.shadow_soft_size = w
    o = link(b.data.objects.new("light", d))
    o.location = loc
    o.rotation_euler = (V(at) - V(loc)).to_track_quat("-Z", "Y").to_euler()


def setup():
    global S, cam, wood, oak, wall, cloth
    S = s.S
    cam = s.cam
    cam.data.type = "PERSP"
    cam.data.clip_end = 300
    S.render.engine = "CYCLES"
    S.cycles.samples = 10
    S.cycles.max_bounces = 1
    S.cycles.use_denoising = False
    S.render.resolution_x = 864
    S.render.resolution_y = 486
    S.world.use_nodes = True
    n = S.world.node_tree.nodes
    l = S.world.node_tree.links.new
    sky = n.new("ShaderNodeMixRGB")
    l(n.new("ShaderNodeLightPath").outputs[0], sky.inputs[0])
    sky.inputs[1].default_value = (0.58, 0.64, 0.8, 1)
    sky.inputs[2].default_value = (0.035, 0.35, 0.71, 1)
    noise = n.new("ShaderNodeTexNoise")
    noise.inputs[2].default_value = 6
    l(n.new("ShaderNodeTexCoord").outputs["Normal"], noise.inputs[0])
    a = n.new("ShaderNodeMapRange")
    a.inputs[1].default_value = 0.5
    a.inputs[2].default_value = 0.8
    a.inputs[4].default_value = 0.36
    l(noise.outputs[0], a.inputs[0])
    q = n.new("ShaderNodeMixRGB")
    q.inputs[1].default_value = (0.026, 0.26, 0.56, 1)
    q.inputs[2].default_value = (0.68, 0.87, 1, 1)
    l(a.outputs[0], q.inputs[0])
    l(q.outputs[0], sky.inputs[2])
    l(sky.outputs[0], n.get("Background").inputs[0])
    n.get("Background").inputs[1].default_value = 0.94
    wood = texmat("wood_table_001", 4, (1.85, 1.7, 1.65), (0.025, 0.009, 0.003))
    oak = texmat("wooden_floor_02", 16, (0.62, 0.55, 0.5))
    wall = texmat("sandy_gravel", 9, (0.65, 0.7, 0.85), (0.41, 0.39, 0.35))
    cloth = texmat("sandy_gravel", 1, (0.4, 0.43, 0.47), (0.051, 0.048, 0.046))
    for ma in b.data.materials:
        if not ma.use_nodes:
            continue
        p = ma.node_tree.nodes.get("Principled BSDF")
        if not p:
            continue
        p.inputs["Specular IOR Level"].default_value = 0.086
        if ma.name in ["ffffff", "Milk"]:
            p.inputs["Emission Color"].default_value = (1, 1, 1, 1)
            p.inputs["Emission Strength"].default_value = 1.1
        if ma.name == "Honey":
            p.inputs[0].default_value = (0.95, 0.51, 0.195, 1)
        if ma.name == "Cocoa":
            p.inputs[0].default_value = (0.215, 0.059, 0.015, 1)


def camera(at, eye, lens):
    m.view(at, eye, 14)
    cam.data.lens = lens


def tree(x, y, h, g, k="tree_oak"):
    if k not in s.cache:
        b.ops.import_scene.gltf(filepath=str(D / (k + ".glb")))
        allobs = list(b.context.selected_objects)
        obj = next(i for i in allobs if i.type == "MESH")
        s.cache[k] = obj.data.copy()
        for a in allobs:
            b.data.objects.remove(a, do_unlink=True)
    me = s.cache[k].copy()
    o = link(b.data.objects.new("Oak", me))
    o.location = (x, y, 0)
    o.rotation_euler.z = rng.random() * 6
    o.scale = (h / o.dimensions.z,) * 3
    for j, c in enumerate(me.materials):
        me.materials[j] = color(g if "leaf" in c.name else "6c361c")


def house(x, y, g, roof):
    a = empty("Neighbour", (x, y, 0))
    t = "52251b"
    box((0, 0, 4.5), (13, 10, 9), g, a)
    for i in range(20):
        box((0, 0, 9 + i * 0.18), (13 - 0.65 * i, 10, 0.19), g, a)
    for sign in [-1, 1]:
        box((3.47 * sign, 0, 10.8), (8.33, 11.5, 0.52), roof, a).rotation_euler.y = (
            sign * 0.509
        )
        for z in [2.9, 7.25]:
            xx = 3.98 * sign
            box((xx, -5.14, z), (2.56, 0.19, 2.79), t, a)
            box((xx, -5.25, z), (2.07, 0.06, 2.44), "22425f", a)
            box((xx, -5.31, z), (0.135, 0.07, 2.5), t, a)
            box((xx, -5.31, z), (2.2, 0.07, 0.14), t, a)
        box((sign * 6.29, -5.1, 4.55), (0.41, 0.36, 9.25), t, a)
    box((0, -5.12, 4.91), (13.1, 0.33, 0.41), t, a)
    box((0, -5.05, 2), (2.3, 0.33, 4), wood, a)


def yard():
    lamp((0, -6, 7), 895, 8)
    grass = texmat("leafy_grass", 9, (0.71, 1.98, 0.4), (0.022, 0.075, 0.006))
    box((0, 0, -0.12), (180, 180, 0.23), grass)
    for i in range(-57, 58):
        box((i * 0.52, 13, 1.61), (0.46, 0.13, 3.22), wood)
    for z in [0.64, 2.37]:
        box((0, 13.14, z), (60, 0.18, 0.2), wood)
    for i in range(16):
        tree(
            rng.uniform(-45, 45),
            rng.uniform(34, 54),
            rng.uniform(9, 20),
            rng.choice(["146236", "076338", "297b25"]),
            "tree_oak",
        )
    house(-14, 29, "ffefce", "a13418")
    house(18, 26, "32732e", "253353")
    for x, y, h, c in [
        (-13, 9, 12, "72b212"),
        (-4, 21, 11, "2d8313"),
        (6, 16, 14, "4fa51b"),
        (17, 10, 14, "90d014"),
    ]:
        tree(x, y, h, c)
    lamp((-10, -12, 17), 2.26, 0.206, (1, 0.91, 0.74), kind="SUN")


def kitchen():
    box((0, 1, 12.2), (40, 32, 0.4), "fff7de")
    box((-17, 3, 6), (1, 21, 12), "f3e4bc")
    box((16, 3, 6), (1, 21, 12), "f3e4bc")
    box((0, 9, -0.11), (45, 16, 0.22), oak)
    box((0, -6, -0.13), (45, 14, 0.2), "8b7967")
    for x in range(-8, 9):
        for y in range(6):
            box(
                (x * 2.2, -0.12 - y * 2.2, -0.043),
                (2.18, 2.18, 0.091),
                "efe7d3" if (x + y) % 2 else "d3d0c9",
            )
    box((0, 1, 0.02), (45, 0.11, 0.06), "b88231")
    for x, w in [(-12, 9), (0.5, 5), (13, 9)]:
        box((x, 13, 6), (w, 0.3, 12), "f5db9c")
    for z, d in [(1.45, 2.9), (10.55, 3.1)]:
        box((0, 13, z), (33, 0.31, d), "f5db9c")
    for x in [-4.75, 5.75]:
        for z in [2.89, 8.98]:
            box((x, 12.85, z), (6, 0.52, 0.16), "fff9ec")
        for dx in [-2.75, 2.75]:
            box((x + dx, 12.87, 5.91), (0.18, 0.31, 6.15), "fff9ec")
    box((0, 12.75, 0.23), (33, 0.18, 0.46), "fdf2de")
    box((0, 29, -0.13), (85, 30, 0.24), "56a738")
    box((0, 21, 0), (75, 7, 0.02), "4f5962")
    house(-5, 33, "fbecb2", "bd3021")
    tree(7, 25, 14, "5baf21")
    for k in (0,):
        x = -3 + k * 11
        box((x, 6, 0.97), (8.8, 3.24, 1.21), cloth, r=0.21)
        box((x, 4.62, 2.12), (8.76, 0.66, 2.78), cloth, r=0.21)
        for h in (-1, 1):
            box((x + h * 4.07, 6, 1.73), (0.86, 3.28, 1.71), cloth, r=0.24)
            box((x + h * 3.84, 5, 0.27), (0.43, 0.48, 0.54), wood)
    box((-2.4, 11.66, 1.16), (9.24, 1.55, 2.28), wood)
    for x in [-5.34, -2.4, 0.54]:
        box((x, 10.83, 1.15), (2.81, 0.12, 1.94), "62341e")
    box((-2.4, 11.5, 4.43), (7.01, 0.3, 4.21), "171623")
    box((-2.4, 11.32, 4.43), (6.74, 0.09, 3.92), "131b27")
    for x in [-10, 3.72]:
        disc(None, (x, 9.94, 1.01), 0.89, 2, "c67b43")
        for j in range(12):
            o = oval(
                None,
                (x + 0.64 * cos(j * 2), 9.94 + 0.65 * sin(j * 2), 3.1 + sin(j) * 0.53),
                (0.85, 0.28, 3.3),
                ["24741e", "378932", "205425"][j % 3],
            )
            o.rotation_euler = (0.41 * sin(j), 0.68 * cos(2 * j), j)
    for x in [-10]:
        for size, c, y in [(3.46, wood, 12.78), (3.1, "84bcc3", 12.64)]:
            box((x, y, 5.66), (size, 0.13, size * 0.77), c)
        disc(None, (x + 0.53, 12.47, 6), 0.48, 0.07, "ffd93d", 90)
        box((x, 12.43, 5.08), (3.06, 0.11, 1.14), "6d9933")
    lamp((0, -5, 10), 980, 9)
    lamp((6, 9, 8), 700, 6, (0.98, 0.94, 0.91))
    lamp((-7, -3, 7), 285, 5, (1, 0.98, 0.97))


def room():
    box((24, -1, 6), (0.5, 26, 13), wall)
    box((0, 0, -0.1), (49, 35, 0.21), "ecd6ad")
    box((0, 11, 6), (49, 0.51, 13), wall)
    box((0, 0, 12.31), (49, 34, 0.37), wall)
    box((0, 10.68, 11.53), (49, 0.31, 0.2), "c89618")
    box((0, 10.66, 0.25), (49, 0.34, 0.51), "966f24")
    box((0, 3.24, 0.045), (22, 4.36, 0.06), "b3362a")
    for x in [-13, -6, 1, 8, 15]:
        for dx in [-2.58, 2.58]:
            for y in [3.3, 10]:
                box((x + dx, y, 0.7), (0.28, 0.29, 1.4), wood)
        box((x, 6.62, 1.32), (5.35, 7, 0.61), wood)
        box((x, 6.62, 1.82), (5.27, 6.97, 0.53), "fff7e6", r=0.15)
        box((x, 3.23, 2.04), (5.47, 0.21, 2.32), wood)
        box((x, 10, 2.64), (5.47, 0.21, 2.79), wood)
        box((x, 9, 2.33), (3.23, 1.31, 0.56), "fffaf4", r=0.21)
        box((x - 3.5, 8.3, 1.19), (1.42, 1.32, 2.39), wood)
        oval(None, (x - 3.5, 8.28, 2.85), (0.71, 0.71, 0.94), bright("fff4cf", 3))
        lamp((x - 3.5, 8.26, 3.2), 62, 0.69, kind="POINT")
    for i in range(-6, 7):
        for j in range(-2, 5):
            disc(None, (i * 2.52, j * 2.47, 12.08), 0.29, 0.12, bright("fff7ee", 2.5))
    for x in [-12, 12]:
        box((x, 3, 5.96), (1.44, 1.44, 12), wall)
        box((x, 3, 0.26), (1.64, 1.64, 0.53), "e3ad32")
    for i in range(10):
        t = pi * 0.2 * i
        rod(
            None,
            (3.87, 10.68, 5.41),
            (3.87 + 1.76 * cos(t), 10.68, 5.41 + 1.75 * sin(t)),
            0.064,
            "352a24",
        )
    for x in [-7, 7]:
        lamp((x, 4, 10.5), 770, 7)
    lamp((0, -7, 8.5), 585, 8)


def bots():
    p = texmat("sandy_gravel", 3, (1, 1, 1), (0.49, 0.46, 0.37))
    mortar = "b6a88b"
    red = "ff1612"
    black = "1c1b1c"

    def bricks(a, x, y, z, w, d, h, cols, rows):
        box((x, y, z), (w - 0.042, d - 0.042, h - 0.036), mortar, a)
        for i in range(rows):
            step = w / cols
            for j in range(cols + i % 2):
                l = max(0, step * (j - 0.5 * (i % 2)))
                r = min(w, step * (j + 1 - 0.5 * (i % 2)))
                box(
                    (x - w / 2 + (l + r) / 2, y, z - h / 2 + h * (i + 0.5) / rows),
                    (r - l - 0.044, d, h / rows - 0.041),
                    p if random.random() > 0.08 else "d95b2c",
                    a,
                )

    a = empty("Kitchen wall", (-6.33, 0.19, 0))
    a.rotation_euler.z = 0.69
    bricks(a, 0, 0, 4.65, 3.51, 1.98, 5.16, 3, 10)
    bricks(a, 0, 0, 8.13, 3, 1.87, 2, 3, 4)
    for si in (-1, 1):
        box((si * 0.65, -0.953, 8.14), (0.69, 0.1, 0.25), bright("ffdd05", 0.6), a)
        bricks(a, si * 0.92, -0.18, 1.13, 1.55, 2.48, 2.26, 2, 4)
        bricks(a, si * 2.02, 0, 6.43, 1.45, 2.23, 1.84, 2, 3)
    box((0, -0.976, 7.61), (1.36, 0.11, 0.12), black, a)
    c = empty("Car", (6.64, 0.47, 0))
    c.rotation_euler.z = -0.83
    box((0, 0, 4.65), (3.67, 2.96, 6.3), red, c)
    for z in (2.54, 7.04):
        box((0, 0, z), (3.74, 3.06, 0.29), "fff7ed", c)
    box((0, 0, 8.1), (3.21, 2.47, 2.02), red, c)
    box((0, -1.23, 8.15), (3.24, 0.1, 0.94), black, c)
    for si in (-1, 1):
        disc(c, (si * 1, -1.33, 8.15), 0.397, 0.17, bright("fffffc", 0.5), 90)
        o = disc(c, (si * 1.72, 0, 1.46), 1.46, 0.78, "101012", 90)
        o.rotation_euler = (0, 1.57, 0)
        disc(c, (si * 2.12, 0, 1.46), 0.77, 0.092, "ced5d9").rotation_euler.y = 1.57
    h = empty("Invisible", (0.48, 2.61, 0.1))
    h.rotation_euler.y = 0.095
    box((0, 0, 4.06), (3.8, 2.47, 7.59), "fffaf2", h)
    box((0, 0, 8.43), (2.77, 2.39, 2.06), "fffdf8", h)
    box((0, -1.2, 8.62), (2.76, 0.14, 0.44), bright("01dfff", 0.45), h)
    box((0, -1.27, 7.97), (2.12, 0.18, 0.32), "9a9c9a", h)
    for si in [-1, 1]:
        side = "Left" if si < 0 else "Right"
        end = at(side + " Arm", (si * 1.46, 0, 2.22))
        arm = at(side + " Arm", (si * 1.48, 0, 3.17))
        rod(
            None,
            (si * 1.7, 2.54, 7.12),
            arm + V((0, 0.58, 0.32)),
            1.65,
            "eeeae3",
            "box",
        )
        rod(
            None,
            arm + V((0, 0.48, 0.43)),
            arm + V((0, -0.1, 0.23)),
            1.71,
            "00d9ff",
            "box",
        )
        elbow = V((si * 4.89, -1.43, 5.52))
        top = V((si * 5.88, 0.24, 6.49))
        rod(None, top, elbow, 1.41, black if si > 0 else p, "box")
        rod(None, elbow, end, 1.61, p if si < 0 else black, "box")
        box(end, (1.62, 1.62, 1.26), p if si < 0 else black, r=0.1).rotation_euler.y = (
            -0.33 * si
        )
        if si > 0:
            door = empty("Door", elbow + V((0.39, -0.04, -0.63)))
            door.rotation_euler = (0, -0.46, -0.58)
            box((0, 0, 0), (2.96, 1.45, 3.69), red, door)
            box((0, -0.755, 0.63), (2.38, 0.11, 1.46), "123962", door)
            box((-0.77, -0.81, -0.46), (0.58, 0.06, 0.15), "f7faff", door)
    dirt = empty("Underground", (-3.1, -4, -1.56))
    dirt.rotation_euler.z = 2.5
    box((0, 0, 1.12), (3.14, 2.55, 2.09), "949599", dirt)
    oval(dirt, (0, 0, 2.54), (2.39, 2.39, 2.08), "aaa8a7")
    rod(dirt, (0, 0, 3.4), (0, 0, 4.08), 0.12, black)
    oval(dirt, (0, 0, 4.1), (0.34,) * 3, red)
    for si in (-1, 1):
        rod(None, (si * 1.22 - 3.1, -4, 0.82), (si * 1, 0, 1.15), 0.93, "828383", "box")


def build_set(name):
    """Build once after stage.start(). Does not add robots or change the rig pose."""
    builder = {"kitchen": kitchen, "yard": yard, "room": room}[name]
    rng.seed(4)
    setup()
    builder()
    S["storytime_environment"] = name


def sample(name):
    """Only the review stills add actors, the robot mock-ups and shot-specific framing."""
    if name == "kitchen":
        m.offer(legacy_set=False)(0.28)
        s.A.rotation_mode = "XYZ"
        s.A.rotation_euler.z = -0.93
        m.rot("Head", 24, 0, -8)
        s.A.location.z = 0.009
        build_set(name)
        camera((0.32, 0, 4.24), (-3.1, -15.6, 5.8), 31)
    elif name == "yard":
        m.init(False)
        pose(6, (35, 35), -3, 0, (-9, -9))
        build_set(name)
        bots()
        camera((0, 0, 5.19), (-1.7, -16, 3.35), 30)
    else:
        m.grief(legacy_set=False)(0.19)
        build_set(name)
        camera((0, -1, 5.73), (-5.25, -16, 9.95), 35)
    b.context.view_layer.update()
    if cam.data.type != "PERSP" or not any(obj.type == "LIGHT" for obj in S.objects):
        raise RuntimeError(f"Missing perspective camera or lights in {name}")
    for image in b.data.images:
        if (
            image.source == "FILE"
            and image.users
            and not image.packed_file
            and not Path(b.path.abspath(image.filepath)).is_file()
        ):
            raise FileNotFoundError(image.filepath)
    print("SET OK", name, len(S.objects), cam.data.type, cam.data.lens, flush=True)


def main():
    args = sys.argv[sys.argv.index("--") + 1 :]
    if args == ["--check"]:
        for name in NAMES:
            sample(name)
        return
    if len(args) != 1 or args[0] not in NAMES:
        raise SystemExit("bash run environment kitchen|yard|room|--check")
    name = args[0]
    sample(name)
    out = ROOT / "out" / "environment"
    out.mkdir(parents=True, exist_ok=True)
    S.render.filepath = str(out / (name + ".png"))
    b.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
