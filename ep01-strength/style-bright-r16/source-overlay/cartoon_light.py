"""EP01 S01 owner bright cartoon palette. Art/light-only authoring; never renders.

Apply AFTER the exact R14 source stage is scoped, and before the Blender save.
No actor, face/Misc, rig, wardrobe, UV, mesh geometry, transform, animation,
camera, clipping, source timing, prop custody or real enclosure is modified.
"""
from __future__ import annotations

import json
import re
from collections import Counter
from hashlib import sha256

import bpy
from strength_core import color as srgb_to_scene

PROFILE = "owner_bright_cartoon_20270101_A1-S01-r16"
ROOMS = (
    ("Morning kitchen", "F1E480", "F6F2DF", "FAF6E9", 2450., 1720., 9.2, 8.1),
    ("Upstairs mint bathroom", "B0E6D7", "F5F4EC", "F3F8F2", 2460., 1660., 8.8, 8.6),
    ("Family mint living room", "98DBCA", "BD692F", "FAF5E7", 2350., 1530., 9.0, 8.2),
)
# Explicitly authored diffuse set/prop objects. Suffixes arise only from
# Blender's real same-mesh-name numbering; accept no fuzzy/slotted actor.
PAINT_EXACT = {
    "Morning kitchen real matte ceiling":"FAF6E9",
    "Kitchen stone service counter":"72929F",
    "Fridge deeply shaded rear liner":"BADEE1",
    "Basin hollow actual pan":"DBE9EB",
    "Bathroom mirror tinted face":"B5DCD7",
    "Living rug cyan":"70CBDC",
    "Living television blue landscape":"64A9DA",
    "Tv landscape hill":"72BC49",
    "Two-sided ivory sign plate":"85C4DC",
    "Reverse help":"B40B15",
}
PAINT_REPEAT = {
    "Kitchen blue shaker cabinet":"78B7D0",
    "Kitchen inset frame":"A1D3DC",
    "Fridge empty blue glass shelf":"A1CED7",
    "Bathroom porcelain check":"E4EFEB",
}
BALANCED_VIEW = 'Standard'
BALANCED_LOOK = 'None'
BALANCED_EXPOSURE = -.23

def named_base(name):
    return re.sub(r"\.[0-9]{3}$", "", name)

def no_source_block_edits(scene):
    """Conservative exact snapshot of structural state before/after paint."""
    return (
      len(scene.objects),
      int(scene.frame_start), int(scene.frame_end),
      str(scene.render.engine), int(scene.render.resolution_x),
      int(scene.render.resolution_y), int(scene.render.fps), float(scene.render.fps_base),
      str(scene.camera.name) if scene.camera else "",
      tuple(sorted((m.frame,m.name,m.camera.name if m.camera else "") for m in scene.timeline_markers)),
      tuple(sorted((o.name,o.type,o.parent.name if o.parent else "",
          o.data.name if o.data else "", o.hide_render, tuple(a for row in o.matrix_world for a in row),
          o.animation_data.action.name if o.animation_data and o.animation_data.action else "",
          len(o.data.vertices) if o.type=="MESH" else None,
          len(o.data.polygons) if o.type=="MESH" else None,
          tuple((mod.name,mod.type) for mod in o.modifiers)) for o in scene.objects)),
    )

def protected_slot_names(actors,scene):
    roots={o.name for o in actors}
    children=set(roots)
    for o in actors: children.update(x.name for x in o.children_recursive)
    brush=scene.objects.get("Single real blue toothbrush")
    if brush is None: raise ValueError("original source toothbrush missing")
    children.update({brush.name, *(x.name for x in brush.children_recursive)})
    slots={n: tuple((z.link,z.material.name if z.material else "",
          z.material.node_tree.name if z.material and z.material.node_tree else "")
          for z in scene.objects[n].material_slots) for n in sorted(children)}
    return children,slots

def pick_paint(o):
    n=o.name
    if n in PAINT_EXACT: return PAINT_EXACT[n]
    b=named_base(n)
    if b in PAINT_REPEAT: return PAINT_REPEAT[b]
    for root,wall,ground,roof,*_ in ROOMS:
       if n==root+" floor": return ground
       if n==root+" actual enclosing ceiling": return roof
       if n==root+" far wall" or n.startswith((root+" side return ",root+" joining upper ")): return wall
    return None

def apply_owner_bright_cartoon(scene):
    if scene.get("owner_style_profile_applied"):
       raise ValueError("the current source should receive this owner style exactly once")
    if (scene.name!="EP01 Strength | V1.1 | native portrait"
       or list(scene.get("exact_existing_source_output_ordinal_range",[]))!=[0,148]
       or (scene.frame_start,scene.frame_end)!=(1,149)
       or scene.render.engine!="CYCLES"
       or len(scene.timeline_markers)!=6):
       raise ValueError("expected the exact approved A1 R14 S01 source motion scope")
    cast=[o for o in scene.objects if o.get("family_actor_id")]
    if len(cast)!=8 or not {"Redhead","DadTank"}<={o["family_actor_id"] for o in cast}:
       raise ValueError("do not substitute family cast to change shading")
    structure=no_source_block_edits(scene)
    protected_before, originals=protected_slot_names(cast,scene)
    materials={}
    material_count=Counter()
    selective_material_modes=Counter()
    for obj in scene.objects:
       hex_code=pick_paint(obj)
       if hex_code is None: continue
       if obj.name in protected_before or obj.type not in ("MESH","FONT") or len(obj.material_slots)!=1:
          raise ValueError("paint escaped its molded authored set/prop whitelist")
       slot=obj.material_slots[0]
       original=slot.material
       if original is None or not original.use_nodes:
          raise ValueError("expected truly native simple diffuse set paint")
       bsdf=next((n for n in original.node_tree.nodes if n.type=="BSDF_PRINCIPLED"),None)
       if bsdf is None or bsdf.inputs["Base Color"].is_linked:
          raise ValueError("do not overwrite linked textures or asset-specific surface maps")
       mode=('contrast_ink' if obj.name=='Reverse help' else 'soft_ceiling' if obj.name.endswith(('actual enclosing ceiling','real matte ceiling')) else 'matte_geometry')
       key=(original.name,hex_code,mode)
       if key not in materials:
          m=original.copy()
          m.name="EP01 clean cartoon matte "+hex_code+" | "+original.name
          m.diffuse_color=(*srgb_to_scene(hex_code),1.0)
          p=next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
          p.inputs["Base Color"].default_value=m.diffuse_color
          p.inputs["Roughness"].default_value=.82
          p.inputs["Metallic"].default_value=0.
          p.inputs["Specular IOR Level"].default_value=0. if mode=='contrast_ink' else .21
          if mode=='contrast_ink':
             # Actual f90 R15 rendered ink was close to RGB251/164/157.
             # Reduce ink energy and glare independently. It is painted, not emissive.
             p.inputs["Roughness"].default_value=1.
          elif mode=='soft_ceiling':
             # Very mild lit-paint response on the three existing closed ceilings.
             # Not a modeled light or new light object; no actor materials touched.
             p.inputs["Emission Color"].default_value=m.diffuse_color
             p.inputs["Emission Strength"].default_value=.09
          materials[key]=m
       # Object override leaves original shared mesh data and material array untouched.
       slot.link="OBJECT"
       slot.material=materials[key]
       material_count[hex_code]+=1
       selective_material_modes[mode]+=1
    if not all(n in scene.objects for n in PAINT_EXACT) or len(material_count)<12 or selective_material_modes['soft_ceiling']!=3 or selective_material_modes['contrast_ink']!=1:
       raise ValueError("expected native rooms and the same physical story sign")
    lights={}
    for root,_,_,_,wk,wf,sk,sf in ROOMS:
       for role,watts,size,tint in (("key",wk,sk,(1.0,.985,.950)),("fill",wf,sf,(.953,.979,1.0))):
          obj=scene.objects[root+" "+role]
          if obj.type!="LIGHT" or obj.data.type!="AREA" or obj.name in protected_before or obj.data.animation_data:
             raise ValueError("unknown or animated key/fill outside six static authored room emitters")
          before=[round(obj.data.energy,4),round(obj.data.size,4),list(obj.data.color)]
          obj.data.energy=watts; obj.data.size=size; obj.data.color=tint
          lights[obj.name]={"before":before,"after":[watts,size,list(tint)]}
    old_look={"view":scene.view_settings.view_transform,"look":scene.view_settings.look,
      "exposure":scene.view_settings.exposure,"world_fill":scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value}
    if old_look["view"]!="AgX" or old_look["exposure"]!=0.0 or scene.world.name!="Soft sky gradient":
       raise ValueError("unexpected previous grade; cannot safely layer adjustment")
    scene.view_settings.view_transform=BALANCED_VIEW
    scene.view_settings.look=BALANCED_LOOK
    scene.view_settings.exposure=BALANCED_EXPOSURE
    bg=scene.world.node_tree.nodes["Background"]
    bg.inputs["Strength"].default_value=.50
    bg.inputs["Color"].default_value=(*srgb_to_scene("E5EFF9"),1.)
    if structure!=no_source_block_edits(scene) or originals!=protected_slot_names(cast,scene)[1]:
       raise ValueError("non-style actor, mesh, camera, or timing regression")
    report={
       "profile":PROFILE,"authoring_only_need_real_standard_github_witnesses":True,
       "purpose":"Owner colorful stylized 3D cartoon: neutral controlled highlights, local light, matte set paint, brighter yellow room and deep red non-emissive sign ink.",
       "retained_structure_sha256":sha256(repr(structure).encode()).hexdigest(),
       "protected_actor_and_toothbrush_slots":len(originals),
       "explicit_paint_counts":dict(sorted(material_count.items())),
       "selective_material_modes":dict(selective_material_modes),
       "static_light_changes":lights,"view_before":old_look,
       "view_after":{"view":BALANCED_VIEW,"look":BALANCED_LOOK,"exposure":BALANCED_EXPOSURE,"world_fill":.50},
       "bounded_only_requested_out_ordinals":[25,63,90,136],
       "not_stage_or_color_approval":True,
    }
    scene["owner_style_profile_applied"]=PROFILE
    scene["owner_bright_cartoon_authoring_proof"]=json.dumps(report,sort_keys=True)
    return report
