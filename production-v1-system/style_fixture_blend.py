"""Synthetic stylized lock fixture; no user models, source or music."""
import bpy,json,sys
from pathlib import Path
from mathutils import Vector
p=Path(sys.argv[sys.argv.index("--")+1]);variant=sys.argv[sys.argv.index("--")+2]
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine="BLENDER_WORKBENCH";s.render.resolution_x=96;s.render.resolution_y=160;s.render.resolution_percentage=100
s.render.fps=30;s.render.fps_base=1;s.frame_start=1;s.frame_end=4
s.display.shading.color_type="MATERIAL";s.display.render_aa="FXAA"
def material(name,color):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);return m
def cube(name,loc,scale,color,parent=None,design=0):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o=bpy.context.object;o.name=name;o.parent=parent;o.location=loc
    # Actual apparel geometry changes in mesh data, not just object tint.
    for v in o.data.vertices:
        co=v.co
        co.x*=scale[0];co.y*=scale[1];co.z*=scale[2]
        if design and co.z>0:co.x*=1+design
    o.data.materials.append(material(name+"-mat",color))
    return o
inv={"actors":{},"art":{},"cameras":["Camera"],"prop_anchors":{"book":"Book-anchor"},"support_probes":[]}
for actor,orig,hc in [("red",-1.1,(.65,.03,.04)),("black",1.1,(.03,.03,.04))]:
    x=orig if variant in {"donor","wrong-position"} else -orig
    if variant=="motion" and actor=="red":x+=.12
    bpy.ops.object.empty_add();r=bpy.context.object;r.name=actor+"-root"
    for i in range(1,5):
        r.location=(x+.025*(i-1),0,0);r.keyframe_insert("location",frame=i)
    parts=[{"object":r.name,"part_id":"root","native_joint":True,"rest_id":"test-r6-root"}]
    skin=(.82,.57,.38) if variant!="skin" or actor!="red" else (.65,.03,.04)
    hair=hc if variant!="hair" or actor!="red" else (.1,.8,.2)
    is_new=variant not in {"donor","tint"}
    for label,z,scale,color,role,design in [
      ("skin",.32,(.25,.3,.55),skin,"skin",0),
      ("face",1.20,(.42,.35,.4),(.9,.66,.45),"face",0),
      ("hair",1.46,(.49,.40,.18),hair,"hair",0),
      ("jacket",.80,(.5,.38,.46),(.08,.06,.09) if variant=="donor" else ((.65,.04,.07) if actor=="red" else (.1,.23,.5)),"wardrobe",.22 if is_new else 0),
      ("jeans",.20,(.42,.35,.38),(.15,.2,.38) if variant!="ward" or actor!="red" else (.5,.7,.1),"wardrobe",.12 if is_new else 0)]:
        o=cube(actor+"-"+label,(0,0,z),scale,color,r,design)
        parts.append({"object":o.name,"part_id":label,"material_roles":{"0":role}})
    inv["actors"]["Redhead" if actor=="red" else actor]={"parts":parts}
    inv["support_probes"].append({"id":actor+"-sole","object":actor+"-jeans","local_point":[0,0,-.19],"distance":2})
floor=cube("Floor",(0,0,-.08),(5,5,.10),(.4,.48,.54))
inv["art"]["Floor"]={"category":"set","collision_check":True,"asset_id":"floor"}
bpy.ops.object.empty_add();anchor=bpy.context.object;anchor.name="Book-anchor"
anchor.location=(0,1,.35)
book=cube("Book",(0,0,0),(.4,.25,.1),(.14,.35,.25),anchor)
inv["art"]["Book"]={"category":"prop","collision_check":True,"asset_id":"book"}
if variant not in {"donor","v11","tint","skin","hair"}:
    # Legitimate art-only modification (the book visual mesh may change).
    book.data.materials[0].diffuse_color=(.65,.4,.1,1)
    x,y,z=(1.10,0,.32) if variant=="collision" else (0,2,1.0)
    wall=cube("Backdrop",(x,y,z),(4,.15,2.2) if variant!="collision" else (.23,.2,.4),(.35,.65,.76))
    inv["art"][wall.name]={"category":"set","collision_check":True,"asset_id":"backdrop"}
bpy.ops.object.camera_add(location=(3,-6,3))
cam=bpy.context.object;cam.name="Camera";cam.rotation_euler=(Vector((0,0,.6))-cam.location).to_track_quat("-Z","Y").to_euler()
cam.data.type="ORTHO";cam.data.ortho_scale=4.0 if variant=="donor" else (4.25 if variant=="camera" else 3.8)
s.camera=cam;s.frame_set(1)
(p.parent/"inventory.json").write_text(json.dumps(inv,sort_keys=True))
bpy.ops.wm.save_as_mainfile(filepath=str(p))
