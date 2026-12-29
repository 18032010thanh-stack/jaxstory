"""Blender 4.3.2. Refinish the approved files directly, without rebuilding anything."""

from pathlib import Path
import sys, json, shutil
from array import array
import hashlib
import bpy as b

root = Path(__file__).resolve().parents[1]
out = root / "out/home"
out.mkdir(exist_ok=True, parents=True)
source = root / "en04/original"
if "--" in sys.argv:
    source = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
assert source != out


# Material overrides leave geometry, floor texture, furniture and cameras untouched.
def finish(key, color, lift=0.0):
    mat = b.data.materials.new("EN04 " + key)
    mat.use_nodes = True
    rgb = tuple((int(color[i : i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)) + (1,)
    mat.diffuse_color = rgb
    p = mat.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = rgb
    p.inputs["Roughness"].default_value = 0.76
    p.inputs["Emission Color"].default_value = rgb
    p.inputs["Emission Strength"].default_value = lift
    return mat


def paint(scene):
    white = finish("White trim", "f8fbff", 0.34)
    plaster = finish("Ivory", "fff9f1", 0.29)
    ceiling = finish("White ceiling", "fffefc", 0.62)
    glazing = finish("Window blue", "459ee9", 1.02)
    sky = glazing.node_tree.nodes["Principled BSDF"]
    sky.inputs["Base Color"].default_value = (0.005, 0.012, 0.02, 1)
    shell = {
        "Wall": plaster,
        "Soffit": ceiling,
        "Hearth wall": plaster,
        "Flat roof": white,
        "Dusk glazing": glazing,
    }
    for name in ["Post", "Sill", "Transom", "Mullion", "Fascia", "High rail", "Batten"]:
        shell[name] = white
    colors = {
        "37675f": "83bcd4",
        "264644": "6499b6",
        "f3d8a2": "9fcee6",
        "cc9d65": "7db4cd",
        "906242": "e0eef4",
        "78adb1": "f3f8ff",
        "284d52": "96afbf",
    }
    cabinet = {k: finish("Kitchen " + k, v, 0.10) for k, v in colors.items()}
    for obj in scene.objects:
        if obj.type != "MESH":
            continue
        base = obj.name.split(".")[0]
        if base in shell:
            obj.material_slots[0].material = shell[base]
        if obj.parent and obj.parent.get("asset", "").startswith("kitchen"):
            for slot in obj.material_slots:
                key = slot.material.name.split(".")[0]
                if key in cabinet:
                    slot.material = cabinet[key]


def geometry(obj):
    mesh = obj.data
    h = hashlib.sha256()
    for data, field, width, fmt in (
        (mesh.vertices, "co", 3, "f"),
        (mesh.edges, "vertices", 2, "i"),
        (mesh.loops, "vertex_index", 1, "i"),
        (mesh.polygons, "loop_start", 1, "i"),
    ):
        values = array(fmt, [0]) * (len(data) * width)
        data.foreach_get(field, values)
        h.update(values)
    return h.hexdigest()


def snapshot(scene):
    b.context.view_layer.update()
    result = {}
    for o in scene.objects:
        info = (
            o.type,
            tuple(tuple(row) for row in o.matrix_world),
            o.hide_render,
            o.hide_viewport,
            o.parent.name if o.parent else None,
        )
        if o.type == "MESH":
            info += (geometry(o),)
        elif o.type == "CAMERA":
            info += (
                o.data.lens,
                o.data.type,
                o.data.ortho_scale,
                o.data.shift_x,
                o.data.shift_y,
            )
        elif o.type == "LIGHT":
            info += (o.data.energy, tuple(o.data.color), o.data.type, o.data.size)
        result[o.name] = info
    return result, scene.camera.name, scene.view_settings.exposure


sys.path.insert(0, str(root / "en04"))
import lighting


def structure(scene):
    objects, camera, exposure = snapshot(scene)
    return {k: v for k, v in objects.items() if v[0] != "LIGHT"}, camera, exposure


report = {}
for file in ["JAX-EN04-Light.blend", "JAX-Family-Home.blend"]:
    b.ops.wm.open_mainfile(
        filepath=str(source / file), load_ui=False, use_scripts=False
    )
    s = b.context.scene
    ref = structure(s)
    paint(s)
    lighting.apply(s)
    b.context.preferences.filepaths.save_version = 0
    b.ops.wm.save_as_mainfile(filepath=str(out / file), compress=True)
    b.ops.wm.open_mainfile(filepath=str(out / file), load_ui=False, use_scripts=False)
    s = b.context.scene
    assert ref == structure(s), file
    assert s["JAX lighting"] == "V2"
    assert all(i.packed_file for i in b.data.images if i.users and i.source == "FILE")
    report[file] = {
        "source_sha256": hashlib.sha256((source / file).read_bytes()).hexdigest(),
        "objects": len(s.objects),
        "geometry_and_cameras_matched": True,
        "lighting": "V2",
        "cameras": len([o for o in s.objects if o.type == "CAMERA"]),
        "lights": len([o for o in s.objects if o.type == "LIGHT"]),
    }
    print(file, report[file])
(out / "palette-check.json").write_text(json.dumps(report, indent=2) + "\n")

for name in ("light.json", "inventory.json"):
    shutil.copy2(root / "en04" / name, out / name)
