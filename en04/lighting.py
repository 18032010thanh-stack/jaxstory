"""Approved family-house V2. Apply once after importing the original layout."""

from math import radians as r
import bpy as b


def tone(o, hexcolor, strength=0):
    mat = o.material_slots[0].material.copy()
    o.material_slots[0].material = mat
    p = mat.node_tree.nodes["Principled BSDF"]
    rgba = tuple((int(hexcolor[i : i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)) + (1,)
    p.inputs["Base Color"].default_value = rgba
    p.inputs["Emission Strength"].default_value = strength
    mat.diffuse_color = rgba


def set_room(s, kitchen):
    """Select the approved kitchen warmth without accumulating color adjustments."""
    for ob in s.objects:
        if ob.type == "LIGHT" and "base_rgb" in ob.data:
            R, G, B = ob.data["base_rgb"]
            ob.data.color = (R * 1.05, G * 1.015, B * 0.79) if kitchen else (R, G, B)
    cocoa = b.data.materials.get("Cocoa")
    if cocoa:
        cocoa.node_tree.nodes["Principled BSDF"].inputs[0].default_value = (
            (0.145, 0.035, 0.009, 1) if kitchen else (0.224, 0.061, 0.015, 1)
        )


def apply(s):
    if s.get("JAX lighting") == "V2":
        return
    for o in s.objects:
        key = o.name.split(".")[0]
        if key in ["Wall", "Hearth wall"]:
            tone(o, "ffe6b4" if o.location.x > 0 else "ffefd8")
        elif key in [
            "Soffit",
            "Batten",
            "High rail",
            "Transom",
            "Mullion",
            "Fascia",
            "Flat roof",
            "Sill",
            "Post",
        ]:
            tone(o, "faf8f5")
        elif key == "Dusk glazing":
            tone(o, "07111d", 0.84)
        elif key == "Island countertop":
            tone(o, "d1b494")
        if o.type == "LIGHT":
            o.data.energy *= 0.77 if o.location.x > 0 else 0.88
            if o.location.x > 0 and o.location.z > 10:
                o.data.color = (1, 0.83, 0.64)
    for mat in b.data.materials:
        if mat.name.startswith("EN04 Kitchen"):
            mat.node_tree.nodes["Principled BSDF"].inputs[
                "Emission Strength"
            ].default_value = 0
        if mat.name.startswith("ffdd94"):
            mat.node_tree.nodes["Principled BSDF"].inputs[
                "Emission Strength"
            ].default_value = 1.25
    for x, watts in [(-16, 430), (0, 360), (15, 465)]:
        light = b.data.lights.new("Soft ceiling bounce", "AREA")
        light.energy = watts
        light.color = (1, 0.89, 0.74) if x > 0 else (1, 0.96, 0.91)
        light.shape = "DISK"
        light.size = 13
        ob = b.data.objects.new("Bounce", light)
        s.collection.objects.link(ob)
        ob.location = (x, 11.6, 6.15)
        ob.rotation_euler.x = r(180)

    for o in s.objects:
        if o.type == "LIGHT" and o.location.x > 0:
            o.data["base_rgb"] = tuple(o.data.color)
    s["JAX lighting"] = "V2"
    s["notes"] = "JAX Storytime | Family Home V2 | 15 Cameras | packed textures"
    s.cycles.max_bounces = 4
    s.cycles.use_denoising = True
    set_room(s, True)
