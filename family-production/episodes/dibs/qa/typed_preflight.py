"""Actual data-only signatures of loaded Blender state. Not an official stock collector, render or review gate."""
from pathlib import Path
import bpy as b,numpy as np,json,hashlib,sys
s=b.context.scene;D=Path(b.data.filepath).parent;inv=json.loads((D/'inventory.json').read_text());obj=sorted(s.objects,key=lambda x:x.name)
def digest(z):return hashlib.sha256(json.dumps(z,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def h(arr):return hashlib.sha256(arr).hexdigest()
def vals(a):return [round(float(x),6)for x in a]
geom={};shader={};images={};static={};motion=[];visibility=[];cams=[];lights=[]
s.frame_set(1);d=b.context.evaluated_depsgraph_get()
for o in obj:
 v=o.evaluated_get(d);static[o.name]=[v.type,v.parent.name if v.parent else None]
 if v.type=='MESH':
  m=v.to_mesh();vv=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',vv);ii=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',ii);geom[o.name]=[h(vv.tobytes()),h(ii.tobytes()),len(vv)//3,len(ii),len(m.polygons)];v.to_mesh_clear()
  shader[o.name]=[(slot.material.name,[(n.name,n.type,n.image.name if n.type=='TEX_IMAGE' and n.image else None)for n in slot.material.node_tree.nodes]if slot.material.use_nodes else None) if slot.material else None for slot in v.material_slots]
for im in b.data.images:images[im.name]=h(bytes(im.packed_file.data))if im.packed_file else None
for f in range(1,115):
 s.frame_set(f);d=b.context.evaluated_depsgraph_get();rs=[];vs=[];cc={};ls={}
 for ob in obj:
  z=ob.evaluated_get(d);rs.append(np.rint(np.array(z.matrix_world)*10000).astype('<i8').tobytes());vs.append(z.hide_render)
  if z.type=='LIGHT':ls[z.name]=vals([z.data.energy,*z.data.color,z.data.size])
  elif z.type=='CAMERA':cc[z.name]=vals([z.data.lens,z.data.clip_start,z.data.clip_end,z.data.sensor_width,z.data.sensor_height,z.data.shift_x,z.data.shift_y])
 motion.append(h(b''.join(rs)));visibility.append(digest(vs));cams.append([s.camera.name,cc]);lights.append(ls)
fields={k:digest(v) for k,v in [('scene_objects_and_parenting',static),('real_local_geometry',geom),('material_image_bindings',shader),('packed_images',images),('visibility_114',visibility),('world_basis_quantized_114',motion),('active_cameras_and_lenses_114',cams),('lighting_114',lights),('roles_and_set_inventory',inv)]}
z={'scope':'Data-only typed observation; official stock per-frame snapshot, physical signoffs and visual witnesses are separate and required. Transform equivalence may need cross-OS numeric review.','native_sha256':h(Path(b.data.filepath).read_bytes()),'fields':fields,'objects':len(obj),'meshes':len(geom),'packed_image_slots':len(images),'frames':114}
(D/'typed-preflight.json').write_text(json.dumps(z,sort_keys=True,indent=2)+'\n');print(z)
