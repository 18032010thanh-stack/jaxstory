import bpy as b,json,math,sys,hashlib,numpy as np
from pathlib import Path
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
from collections import defaultdict
S=b.context.scene;O=b.data.objects
T=O['P01 unique carry-size fire engine'];M=O[T.name+' mesh 0'];D=O['DAD | R6']
def vertices(o):
 e=o.evaluated_get(b.context.evaluated_depsgraph_get());m=e.to_mesh()
 try:return [e.matrix_world@v.co for v in m.vertices]
 finally:e.to_mesh_clear()
def ext(v):return [(min(x[i]for x in v),max(x[i]for x in v))for i in range(3)]
def center(v):return sum(v,V())/len(v)
rows={}
for f in (1,17,24,44,45,68,91,92,106,120,121,125,126,144,171,172,197,220):
 S.frame_set(f);b.context.view_layer.update();p=vertices(M);c=S.camera
 hands={}
 for n in ('Left Hand | sculpt','Right Hand | sculpt'):
  v=vertices(O[n]);cut=sorted(y.z for y in v)[int(len(v)*.70)];hands[n]={'bounds_world':ext(v),'center_world':list(center(v)),'upper_quartile_center':list(center([x for x in v if x.z>=cut]))}
 rows[str(f)]={'toy_root_pos':list(T.location),'toy_root_rot':list(T.rotation_quaternion),'toy_local_geometry_bounds':ext([T.matrix_world.inverted()@x for x in p]),
 'toy_world_bounds':ext(p),'toy_screen':ext([world_to_camera_view(S,c,x)for x in p[::5]]),'dad_shoulder_width':ext(vertices(O['Torso | sculpt'])),'actual_hands':hands,'camera_world':list(c.matrix_world.translation),'camera_right':list(c.matrix_world.to_quaternion()@V((1,0,0)))}
path=Path(sys.argv[sys.argv.index('--')+1]);before=set(O)
b.ops.import_scene.gltf(filepath=str(path));b.context.view_layer.update()
objects=[o for o in O if o not in before];mesh=[o for o in objects if o.type=='MESH'];assert len(mesh)==1
o=mesh[0];p=[o.matrix_world@v.co for v in o.data.vertices];e=ext(p);print('RAW mesh',o.name,len(o.data.vertices),len(o.data.polygons),e,tuple(tuple(q)for q in o.matrix_world),flush=True)
# Inspect actual incoming long-axis sectional mesh and mapped color, no raster.
m=o.data;u=m.uv_layers.active;ma=m.materials[0];node=next(n for n in ma.node_tree.nodes if n.type=='TEX_IMAGE'and n.outputs['Color'].is_linked and any(l.to_socket.name=='Base Color'for l in n.outputs['Color'].links))
im=node.image;w,h=im.size;pixels=np.empty(w*h*4,dtype=np.float32);im.pixels.foreach_get(pixels)
bins=defaultdict(list)
for i,l in enumerate(m.loops):
 v=p[l.vertex_index];tex=u.data[i].uv;x=max(0,min(w-1,int(tex.x*w)));y=max(0,min(h-1,int(tex.y*h)))
 rgba=pixels[(y*w+x)*4:(y*w+x)*4+4].tolist();k=int(min(9,(v.y-e[1][0])/(e[1][1]-e[1][0])*10))
 if len(bins[k])<1600:bins[k].append((v.x,v.y,v.z,list(rgba)))
for k,values in sorted(bins.items()):
 # Top cabin windows/trim dark pixels, red body geometry and silver components.
 dark=sum(1 for x in values if max(x[3][:3])<.12 and x[2]>.35)
 red=sum(1 for x in values if x[3][0]>1.3*max(x[3][1],x[3][2]) and x[3][0]>.16)
 print('section',k,len(values),'upper dark',dark,'red',red, 'maxZ', max(x[2]for x in values))
# Actual source data only numeric local; the live imported asset is not saved.
out=Path(sys.argv[sys.argv.index('--')+2]);out.write_text(json.dumps({'source_asset_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'asset_world_bounds':e,'asset_matrix':[[float(x)for x in q]for q in o.matrix_world],'mesh_vertices':len(o.data.vertices),'mesh_polygons':len(o.data.polygons),'original_native':rows,'asset_sections':{k:{'n':len(v),'upper_dark':sum(1 for x in v if max(x[3][:3])<.12 and x[2]>.35),'red':sum(1 for x in v if x[3][0]>1.3*max(x[3][1],x[3][2]) and x[3][0]>.16)}for k,v in bins.items()}},indent=2)+'\n')
