"""Small original, asset-free 9:16 calibration shot for headless Blender."""
import bpy
from math import radians


def calibration():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, 30
    sc.view_settings.view_transform = "Standard"
    sc.world = bpy.data.worlds.new("Ambient")
    sc.world.color = (.16, .20, .28)
    bpy.ops.object.camera_add(location=(0, 0, 12))
    sc.camera = bpy.context.object
    sc.camera.data.type = "ORTHO"
    sc.camera.data.ortho_scale = 16
    sc.camera.data.sensor_fit = "VERTICAL"
    bpy.ops.object.light_add(type="AREA", location=(-3, 4, 9))
    key = bpy.context.object
    key.data.energy, key.data.shape, key.data.size = 1050, "DISK", 6
    key.rotation_euler = (radians(-15), radians(-18), 0)

    def material(obj, rgb, flat=False):
        mat = bpy.data.materials.new(obj.name)
        mat.diffuse_color = (*rgb, 1)
        if flat:
            mat.use_nodes = True
            tree = mat.node_tree
            light = tree.nodes.new("ShaderNodeEmission")
            light.inputs["Color"].default_value = (*rgb, 1)
            output = next(n for n in tree.nodes if n.type == "OUTPUT_MATERIAL")
            tree.links.new(light.outputs[0], output.inputs["Surface"])
        obj.data.materials.append(mat)

    def box(pos, dims, rgb, radius):
        bpy.ops.mesh.primitive_cube_add(size=1, location=pos)
        ob = bpy.context.object
        ob.dimensions = dims
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        edge = ob.modifiers.new("Edge", "BEVEL")
        edge.width, edge.segments = radius, 5
        material(ob, rgb, flat=pos[2] > 0)
        return ob

    def label(y, size, body, rgb):
        bpy.ops.object.text_add(location=(0, y, .62))
        ob = bpy.context.object
        ob.data.align_x = ob.data.align_y = "CENTER"
        ob.data.body, ob.data.size = body, size
        ob.data.extrude = .012
        material(ob, rgb, flat=True)

    ink, red = (.014, .03, .06), (.9, .025, .038)
    box((0, 0, -1), (20, 24, .25), (.045, .25, .36), .1)
    box((0, 0, 0), (6.35, 12.45, .6), ink, .27)
    box((0, 0, .29), (5.95, 11.98, .22), (.91, .93, .96), .1)
    label(4.6, .56, "JAX   /   STUDIO", ink)
    label(1, 1.65, "30 fps", red)
    label(-.3, .42, "RENDER CHECK", ink)
    box((0, -2, .45), (4.8, .35, .08), (.18, .22, .30), .03)
    meter = box((0, -2, .52), (1, .36, .07), red, .025)
    meter.name = "Meter"
    for frame, width in [(1, .16), (30, 4.76)]:
        meter.scale.x = width
        meter.location.x = -2.4 + width / 2
        for channel in ("scale", "location"):
            meter.keyframe_insert(channel, frame=frame)
    label(-4.65, .40, "9 : 16    /    TEST", ink)
    return sc
