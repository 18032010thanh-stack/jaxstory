"""Reopened staged exact role geometry, linkage, scale and same-action path audit."""
import bpy as b,sys,json,hashlib,math
from pathlib import Path
from mathutils import Vector as V
base,candidate,out=map(Path,sys.argv[sys.argv.index('--')+1:])
names=['Redhead','DAD | R6','BabySister','KarenDriver','TOY | bubble coupe root','Blue sedan','Karen pickup','Amber active emission','Clock minute hand anchor','PARK | original stall center']
def sha(x):return hashlib.file_digest(x.open('rb'),'sha256').hexdigest()
def wire(x):return tuple(round(float(z),7)for z in x)
def compiled(path):
 b.ops.wm.open_mainfile(filepath=str(path.resolve()),use_scripts=False)
 s=b.context.scene;s.frame_set(1);b.context.view_layer.update()
 identities={}
 for role in names[:4]:
  root=s.objects[role];q={}
  for o in [root,*root.children_recursive]:
   if 'license' in o.name.lower():continue
   k={'type':o.type,'parent':o.parent.name if o.parent else None,'parent_type':o.parent_type,'parent_bone':o.parent_bone,'scale':wire(o.scale),
      'native_rest_parent_inverse':tuple(wire(v)for v in o.matrix_parent_inverse)}
   if o.type=='MESH':
    m=o.data
    k['positions']=hashlib.sha256(repr([wire(p.co)for p in m.vertices]).encode()).hexdigest()
    k['faces']=hashlib.sha256(repr([tuple(f.vertices)for f in m.polygons]).encode()).hexdigest()
    k['original_mat_slots']=[z.material.name if z.material else None for z in o.material_slots]
   if o.type=='ARMATURE':
    k['bones']={z.name:(z.parent.name if z.parent else None,[wire(p)for p in z.matrix_local])for z in o.data.bones}
   q[o.name]=k
  identities[role]=q
 fpoints=[1,17,106,143,144,145,146,147,148,149,150,163,185,186,227,228,259,260,270,271,273,292,293,294,295,296,297,298,299,356,1386]
 frames={}
 for f in fpoints:
  s.frame_set(f);b.context.view_layer.update()
  m={}
  for n in names:
   o=s.objects[n];m[n]={'world':tuple(wire(v)for v in o.matrix_world),'hide_render':o.hide_render}
  frames[f]=m
 return identities,frames
aa,a=compiled(base);bb,q=compiled(candidate)
assert aa==bb,'actual original model mesh/topology/rest/parent or body scale changed'
assert all(a[f][n]==q[f][n]for f in a for n in names if n!='KarenDriver'),'Unexpected non-driver authored action change'
seat=b.data.objects['Open cab authored real seat cushion']
s=b.context.scene;cup=[]
for f in [148,260,271,273,295,296,356]:
 s.frame_set(f);b.context.view_layer.update();m=b.data.objects['Karen pickup'].matrix_world
 za=[(m.inverted()@(seat.matrix_world@V(q))).z for q in seat.bound_box]
 root=(m.inverted()@(s.objects['KarenDriver'].matrix_world.translation))
 cup.append({'f':f,'actual_support_plane_upper_local_z':round(max(za),6),'seat_local_mesh_thickness':round(max(za)-min(za),6),'driver_hips_truck_local':wire(root)})
out.write_text(json.dumps({'native_before':sha(base),'native_after':sha(candidate),'independent_actual_local_raw_models_exact_unchanged':list(aa),
  'nondriver_exact_motion_and_hidden_states':len(q),'seat_and_root':cup,
  'seam_scope':'Only candidate pose and existing story cues held; no S01 actual style lock or stage acceptance inherited'},indent=2)+'\n')
print('Original raw rig/meshes/wardrobe slots all four exactly same; no non-driver world action change',len(q),cup[:2])
