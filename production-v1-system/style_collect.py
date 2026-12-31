"""Internal Blender entry point: actual loaded state evidence, not artistic QA."""
import array
import bpy
import hashlib
import json
import math
from collections import Counter
import sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view

def sha(v):
    return hashlib.sha256(json.dumps(v, sort_keys=True, separators=(",",":"),allow_nan=False).encode()).hexdigest()

def fsha(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
    return h.hexdigest()

def matrix(m):
    return [[round(float(v),9) for v in row] for row in m]

def val(v):
    if isinstance(v,(str,bool,int)) or v is None:return v
    if isinstance(v,float):return round(v,9)
    try:return [val(x) for x in v]
    except TypeError:return str(type(v).__name__)

# Read actual image pixels; one cache per collection for static images. Dynamic
# image sequences/movies are not certified as immutable stills; reject unsupported.
img_cache={}
def image(i):
    if not i:return None
    if i.source in {"MOVIE","SEQUENCE","TILED"}:
        raise ValueError("dynamic/tiled texture needs explicitly baked native evidence")
    if i.name_full not in img_cache:
        a=array.array("f",[0])*len(i.pixels)
        if len(a):i.pixels.foreach_get(a)
        img_cache[i.name_full]=[i.name_full,list(i.size),i.colorspace_settings.name,hashlib.sha256(a.tobytes()).hexdigest()]
    return img_cache[i.name_full]

def nodes(tree,seen=None):
    if not tree:return [[],[]]
    seen=set() if seen is None else seen
    if tree.name_full in seen: raise ValueError("recursive node graph")
    out=[]
    for n in sorted(tree.nodes,key=lambda n:n.name):
        data=[n.name,n.bl_idname,[[s.identifier,val(s.default_value)] for s in n.inputs if not s.is_linked and hasattr(s,"default_value")]]
        if getattr(n,"image",None):data.append(image(n.image))
        if n.bl_idname=="ShaderNodeGroup":data.append(nodes(n.node_tree,seen|{tree.name_full}))
        if hasattr(n,"color_ramp"):
            data.append([n.color_ramp.interpolation,[[float(e.position),val(e.color)] for e in n.color_ramp.elements]])
        out.append(data)
    return [out,sorted([l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier] for l in tree.links)]

def mat(m):
    return None if m is None else [m.name_full,val(m.diffuse_color),val(m.roughness),val(m.metallic),nodes(m.node_tree if m.use_nodes else None)]
def art_images(m):
    """Texture/pattern content only; flat color override deliberately excluded."""
    if not m or not m.use_nodes:return []
    def visit(t):
        out=[]
        if t:
            for n in t.nodes:
                if getattr(n,"image",None):out.append(image(n.image))
                if n.bl_idname=="ShaderNodeGroup":out.extend(visit(n.node_tree))
        return out
    return sorted(visit(m.node_tree),key=str)

_LOCAL_GEO={}
_LOCAL_GEO_LIMIT=4096
_OBJECT_MESH_FP={}
_TREE_LOCAL={}

def store_exact_local_geometry(sig,value):
    # Only immutable, fully recomputable canonical digests are evicted.
    # Bound memory even in many-read/shape-changing native jobs.
    if len(_LOCAL_GEO)>=_LOCAL_GEO_LIMIT:_LOCAL_GEO.clear()
    _LOCAL_GEO[sig]=value

def exact_mesh_fast_fp(mesh):
    # Every position, actual topology and protected active UV is read from
    # the evaluated Blender mesh. Raw float distinctions can only reduce cache
    # hits; unchanged raw fields imply unchanged existing geometry() payload.
    h=hashlib.sha256()
    def foreach(seq,k,typecode,m):
        ar=array.array(typecode,[0])*m
        if m:seq.foreach_get(k,ar)
        h.update(k.encode());h.update(m.to_bytes(8,'little'));h.update(ar.tobytes())
    foreach(mesh.vertices,'co','f',3*len(mesh.vertices))
    foreach(mesh.loops,'vertex_index','i',len(mesh.loops))
    for k in ('loop_start','loop_total','material_index'):
        foreach(mesh.polygons,k,'i',len(mesh.polygons))
    uv=mesh.uv_layers.active
    if uv:foreach(uv.data,'uv','f',2*len(uv.data))
    return h.digest()

def geometry_uncached(mesh,role_by_slot=None):
    # Per-material protected regions: include actual linked vertices, topology, UV.
    ou={}
    uv=mesh.uv_layers.active
    for poly in mesh.polygons:
        role=(role_by_slot or {}).get(str(poly.material_index),"all")
        if role_by_slot is not None and role=="all":raise ValueError("unclassified mesh material slot")
        record=[[v,val(mesh.vertices[v].co)] for v in poly.vertices]
        if uv:record.append([val(uv.data[k].uv) for k in poly.loop_indices])
        ou.setdefault(role,[]).append(record)
    return {r:sha(rows) for r,rows in ou.items()}

def geometry(mesh,role_by_slot=None):
    sig=(exact_mesh_fast_fp(mesh), None if role_by_slot is None else tuple(sorted(role_by_slot.items())))
    if sig not in _LOCAL_GEO:store_exact_local_geometry(sig,geometry_uncached(mesh,role_by_slot))
    return _LOCAL_GEO[sig]

def bone_rest(o):
    if o.type!="ARMATURE":return None
    return sorted([b.name,b.parent.name if b.parent else None,matrix(b.matrix_local),val(b.head_local),val(b.tail_local)] for b in o.data.bones)
def object_state(o,deps):
    ev=o.evaluated_get(deps)
    row={"type":o.type,"parent":o.parent.name if o.parent else None,"world":matrix(ev.matrix_world),
         "visibility":[bool(ev.hide_render),bool(o.hide_viewport)],"rotation_mode":o.rotation_mode}
    if o.type=="ARMATURE":
        row["rest"]=bone_rest(o);row["pose"]=sorted([b.name,matrix(b.matrix),b.rotation_mode] for b in ev.pose.bones)
    if o.type=="MESH":
        mesh=ev.to_mesh()
        try:
            fp=exact_mesh_fast_fp(mesh)
            _OBJECT_MESH_FP[o.name]=fp
            sig=(fp,None)
            if sig not in _LOCAL_GEO:store_exact_local_geometry(sig,geometry_uncached(mesh))
            row["evaluated_geometry"]=_LOCAL_GEO[sig]
        finally:ev.to_mesh_clear()
        row["materials"]=[mat(s.material) for s in ev.material_slots]
    return row

def camera_state(o,deps):
    e=o.evaluated_get(deps);d=e.data
    return {"world":matrix(e.matrix_world),"type":d.type,"lens":val(d.lens),"ortho_scale":val(d.ortho_scale),
            "sensor_width":val(d.sensor_width),"sensor_height":val(d.sensor_height),"sensor_fit":d.sensor_fit,
            "shift":[val(d.shift_x),val(d.shift_y)],"clip":[val(d.clip_start),val(d.clip_end)],
            "dof":[bool(d.dof.use_dof),val(d.dof.focus_distance),val(d.dof.aperture_fstop),d.dof.focus_object.name if d.dof.focus_object else None,
                   matrix(d.dof.focus_object.evaluated_get(deps).matrix_world) if d.dof.focus_object else None]}

def art_state(o,deps):
    r=object_state(o,deps)
    if o.type=="LIGHT":
        d=o.evaluated_get(deps).data
        r["light"]=[d.type,val(d.energy),val(d.color),val(d.shadow_soft_size),getattr(d,"shape",None),val(getattr(d,"size",0))]
    return r

def tree_for(o,deps):
    e=o.evaluated_get(deps)
    # At this point actual object_state evaluation already observed same depsgraph mesh.
    k=(_OBJECT_MESH_FP.get(o.name),tuple(tuple(q) for q in e.matrix_world))
    prev=_TREE_LOCAL.get(o.name)
    if k[0] is not None and prev is not None and prev[0]==k:return prev[1]
    mesh=e.to_mesh()
    try:
        verts=[e.matrix_world@v.co for v in mesh.vertices]
        tree=BVHTree.FromPolygons(verts,[list(p.vertices) for p in mesh.polygons],all_triangles=False) if mesh.polygons else None
        if k[0] is not None:_TREE_LOCAL[o.name]=(k,tree)
        return tree
    finally:e.to_mesh_clear()

def solid_inside(o,d,origin):
    e=o.evaluated_get(d)
    # Cheap world AABB rejection avoids copying distant meshes every frame.
    bound=[e.matrix_world@Vector(v) for v in e.bound_box]
    if bound and any(not(min(v[k] for v in bound)<origin[k]<max(v[k] for v in bound)) for k in range(3)):return False
    mesh=e.to_mesh()
    try:
        vs=[e.matrix_world@v.co for v in mesh.vertices]
        ps=[list(p.vertices) for p in mesh.polygons]
        if not vs or not ps:return False
        lo=[min(v[k] for v in vs) for k in range(3)];hi=[max(v[k] for v in vs) for k in range(3)]
        if any(not(lo[k]<origin[k]<hi[k]) for k in range(3)):return False
        counts=Counter(tuple(sorted((poly[i],poly[(i+1)%len(poly)]))) for poly in ps for i in range(len(poly)))
        if not counts or any(n!=2 for n in counts.values()):return False
        tree=BVHTree.FromPolygons(vs,ps,all_triangles=False)
        span=max(hi[k]-lo[k] for k in range(3));eps=max(1e-7,span*1e-7)
        votes=0
        for v in ((1,.173,.347),(.291,1,.431),(.217,.359,1)):
            ray=Vector(v).normalized();p=origin.copy();hits=0
            for _ in range(len(ps)+1):
                loc,_,_,_=tree.ray_cast(p,ray)
                if loc is None:break
                hits+=1;p=loc+ray*eps
            votes+=hits%2
        return votes>=2
    finally:e.to_mesh_clear()

def cinematic_geometry(scene,deps,art_states,art):
    camera=scene.camera.evaluated_get(deps);world=camera.matrix_world;origin=world.translation
    forward=world.to_quaternion()@Vector((0,0,-1));up=world.to_quaternion()@Vector((0,1,0));cd=camera.data
    inside=[]
    for name,row in art.items():
        o=scene.objects[name]
        if o.type=="MESH" and row.get("camera_solid",row["collision_check"]):
            if solid_inside(o,deps,origin):inside.append(name)
        elif o.type=="MESH" and row.get("collision_check") and not row.get("camera_nonsolid_reason","").strip():
            raise ValueError("solid-camera containment excluded without actual reason")
    # Actual camera sample rays near optical axis and towards corners.
    local=cd.view_frame(scene=scene);mx=sum((v.x for v in local))/4;my=sum((v.y for v in local))/4
    mz=sum((v.z for v in local))/4
    dx=(max(v.x for v in local)-min(v.x for v in local))*.30
    dy=(max(v.y for v in local)-min(v.y for v in local))*.30
    hits=[];near=[]
    for u,v in ((0,0),(1,1),(-1,1),(1,-1),(-1,-1)):
        co=Vector((mx+dx*u,my+dy*v,mz))
        if cd.type=="ORTHO":start=world@Vector((co.x,co.y,0));direction=forward
        else:start=origin;direction=(world.to_quaternion()@co).normalized()
        found,point,_,_,hit,_=scene.ray_cast(deps,start,direction,distance=cd.clip_end)
        name=hit.name if found else None
        depth=(point-start).length if found else None
        hits.append({"object":name,"category":"art" if name in art else "actor_or_none","depth":round(depth,6) if depth is not None else None})
        if found and depth<cd.clip_start*.999:near.append(name)
    # Anonymous structural signature: ignore object/asset names and paint. Normalize translation.
    sets=[row for n,row in art_states.items() if art[n]["category"] in {"set","environment"} and row["type"]=="MESH"]
    center=[sum(row["world"][k][3] for row in sets)/len(sets) for k in range(3)] if sets else [0,0,0]
    shapes=[]
    for row in sets:
        m=[list(r) for r in row["world"]]
        for k in range(3):m[k][3]=round(m[k][3]-center[k],6)
        shapes.append(sha([m,row.get("evaluated_geometry")]))
    return {"camera":{"active":scene.camera.name,"position":val(origin),"forward":val(forward),"up":val(up),"type":cd.type,
                      "lens":val(cd.lens),"ortho_scale":val(cd.ortho_scale)},"camera_inside_closed_solid":inside,
            "near_clip_geometry":near,"rays":hits,"set_structure":sha(sorted(shapes))}
args=sys.argv[sys.argv.index("--")+1:]
root=Path(args[0]).resolve(); spec=json.loads((root/"spec.json").read_text())
inv=json.loads((root/spec["inventory"]).read_text())
out=Path(args[1]);s=bpy.context.scene
allowed={(root/x).resolve() for x in [spec["native_blend"],*spec["dependencies"]]}
for reference in bpy.utils.blend_paths(absolute=True,packed=True):
    linked=Path(reference).resolve()
    if linked not in allowed or not linked.is_file():raise ValueError("unlocked/unavailable unpacked dependency in evidence native")
if s.camera is None or s.render.fps!=30 or s.render.fps_base!=1:raise ValueError("actual camera/clock absent")
if [s.render.resolution_x,s.render.resolution_y]!=spec["resolution"] or s.render.resolution_percentage!=100 or s.render.engine!=spec["engine"]:raise ValueError("actual resolution/engine differs")
first,last=spec["output_ordinals"]
actors=inv["actors"];art=inv["art"];cams=inv["cameras"];props=inv["prop_anchors"]
actor_names=[p["object"] for a in actors.values() for p in a["parts"]]
names=actor_names+list(art)+cams+list(props.values())
if len(set(names))!=len(names) or set(names)!=set(o.name for o in s.objects):raise ValueError("every scene object must have exactly one inventory owner; no hidden/unclassified object")
if any(s.objects[n].type=="CAMERA" for n in list(art)+actor_names+list(props.values())) or any(s.objects[n].type!="CAMERA" for n in cams):raise ValueError("camera classification invalid")
if any(s.objects[n].type=="ARMATURE" for n in art):raise ValueError("art may not hide new actor rig")
if any(s.objects[n].type!="EMPTY" for n in props.values()):raise ValueError("semantic prop anchors must be real tracked empties")
for n,r in art.items():
    if r["category"] not in {"set","prop","light","effect","environment"}:raise ValueError("art category invalid")
    if s.objects[n].type=="MESH" and not r["collision_check"] and not r.get("noncontact_reason","").strip():raise ValueError("mesh excluded from collision candidate checks without reason")
# A named actor neutral signature is not proof of donor rights or identity.
identities={}
for actor,a in sorted(actors.items()):
    protected={r:[] for r in ("rig","skin","hair","face","wardrobe_design","wardrobe_appearance")}
    for p in a["parts"]:
        o=s.objects[p["object"]]
        key=p["part_id"]
        if o.type=="ARMATURE": protected["rig"].append([key,bone_rest(o)])
        if p.get("native_joint") is True:
            # Rest basis must be separately author-documented; do not bake current animated location as rest.
            protected["rig"].append([key,o.type,o.parent.name if o.parent else None,p.get("rest_id"),o.rotation_mode])
        if o.type!="MESH":continue
        role=p["material_roles"]
        gs=geometry(o.data,role)
        for slot,r in role.items():
            k=int(slot)
            if r not in {"skin","hair","face","wardrobe","accessory"} or k>=len(o.material_slots):raise ValueError("invalid material region")
            m=o.material_slots[k].material
            if r in {"skin","hair","face"}:protected[r].append([key,gs.get(r),mat(m)])
            if r=="wardrobe":protected["wardrobe_design"].append([key,gs.get(r),art_images(m)]);protected["wardrobe_appearance"].append([key,gs.get(r),mat(m)])
    for r in ("skin","hair","face","rig"):
        if not protected[r] and r not in a.get("absent_regions",{}):raise ValueError(f"actor has no classified {r}; explicit N/A required")
    identities[actor]={k:sha(v) for k,v in protected.items()}
frames={};all_diagnostics={};cinematic={}
for n in range(first,last+1):
    # No stale previous-frame fingerprints can reach BVH if code order evolves.
    _OBJECT_MESH_FP.clear()
    frame=spec["blender_first_frame"]+n-first
    if not s.frame_start<=frame<=s.frame_end:raise ValueError("missing native timeline")
    s.frame_set(frame);d=bpy.context.evaluated_depsgraph_get()
    fixed={"cast":{a:sha([(p["part_id"],object_state(s.objects[p["object"]],d)) for p in x["parts"]]) for a,x in actors.items()},
           "actor_anchors":{a:{p["part_id"]:val(s.objects[p["object"]].evaluated_get(d).matrix_world.translation) for p in x["parts"]} for a,x in actors.items()},
           "cameras":sha({c:camera_state(s.objects[c],d) for c in cams}),"active_camera":s.camera.name,
           "prop_motion":{k:matrix(s.objects[v].evaluated_get(d).matrix_world) for k,v in props.items()}}
    if fixed["active_camera"] not in cams:raise ValueError("unclassified active camera")
    art_states={k:art_state(s.objects[k],d) for k in art}
    frames[str(n)]={"fixed":fixed,"art":{k:sha(v) for k,v in art_states.items()}}
    cinematic[str(n)]=cinematic_geometry(s,d,art_states,art)
    # Real evaluated BVH triangle intersections are candidates, not automatic collision PASS.
    mesh_names=[k for k,v in art.items() if v["collision_check"] and s.objects[k].type=="MESH"]
    btrees={k:tree_for(s.objects[k],d) for k in mesh_names+actor_names if s.objects[k].type=="MESH"}
    pairs=[]
    for an in actor_names:
        if btrees.get(an) is None:continue
        for env in mesh_names:
            if btrees.get(env) is None:continue
            count=len(btrees[an].overlap(btrees[env]))
            if count:pairs.append([an,env,count])
    # Prop/set intersections are equally relevant to new art, not just body/room.
    prop_mesh=[k for k in mesh_names if art[k]["category"]=="prop"]
    considered=set()
    for pr in prop_mesh:
        if btrees.get(pr) is None:continue
        for env in mesh_names:
            if pr==env or btrees.get(env) is None or tuple(sorted((pr,env))) in considered:continue
            considered.add(tuple(sorted((pr,env))))
            count=len(btrees[pr].overlap(btrees[env]))
            if count:pairs.append([pr,env,count])
    projections={}
    for an in actor_names:
        o=s.objects[an].evaluated_get(d)
        if o.type!="MESH":continue
        p=o.matrix_world.translation
        q=world_to_camera_view(s,s.camera,p)
        v=p-s.camera.matrix_world.translation
        hit=None
        if v.length>1e-6:
            found,_,_,_,obj,_=s.ray_cast(d,s.camera.matrix_world.translation,v.normalized(),distance=v.length+.001)
            if found:hit=obj.name
        projections[an]={"center_ndc":val(q),"first_hit":hit,"origin_world":val(p)}
    supports=[]
    for pr in inv.get("support_probes",[]):
        obj=s.objects[pr["object"]].evaluated_get(d)
        point=obj.matrix_world@Vector(pr["local_point"])
        found,where,_,_,hit,_=s.ray_cast(d,point+Vector((0,0,.001)),Vector((0,0,-1)),distance=float(pr.get("distance",10.0)))
        supports.append({"probe":pr["id"],"point":val(point),"gap":round((point-where).z,9) if found else None,"object":hit.name if found else None})
    all_diagnostics[str(n)]={"intersection_candidates":pairs,"camera_points":projections,"support_rays":supports}
result={"schema":1,"method":"actual-loaded-blender-style-v1","native_sha256":fsha(root/spec["native_blend"]),
        "inventory_sha256":fsha(root/spec["inventory"]),"actor_identities":identities,
        "roles":{a:x["parts"] for a,x in actors.items()},"prop_anchors":props,"cameras":cams,
        "frame_range":[first,last],"blender_first_frame":spec["blender_first_frame"],"fps":"30/1",
        "resolution":spec["resolution"],"engine":spec["engine"],
        "camera_render_mapping":[val(s.render.pixel_aspect_x),val(s.render.pixel_aspect_y),int(s.render.frame_map_old),int(s.render.frame_map_new)],"frames":frames,"diagnostics":all_diagnostics,"cinematic":cinematic,
        "limits":"Evidence only. Candidate BVH intersections and point probes do not establish artistic/physical/semantic PASS."}
out.write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n")
