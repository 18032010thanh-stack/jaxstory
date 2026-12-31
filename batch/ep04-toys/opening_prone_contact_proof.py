"""New motion actual active-only terrain/body and original pusher/toy relation.
Each relevant evaluated mesh is tested with actual world BVH for every shot frame. No pixels.
"""
import bpy as b,sys,json,hashlib,time,collections
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from pathlib import Path
S=b.context.scene;O=b.data.objects
keys=['Torso | sculpt','Left Leg | sculpt','Right Leg | sculpt','R6 | Head','Pal Hair | 63690008',
      'Left Arm | sculpt','Right Arm | sculpt','Left Hand | sculpt','Right Hand | sculpt','Redhead | Left Leg','Redhead | Right Leg','P01 unique carry-size fire engine mesh 0']
critical=[(O[n],n) for n in keys]
walls=[o for o in S.objects if o.type=='MESH' and o.name.startswith(('R23 Hall','Entry rug','Entry maple floor','Hall rug selvedge'))]
def fit(o,d):
 e=o.evaluated_get(d)
 if e.hide_render:return None
 m=e.to_mesh()
 try:
  pts=[e.matrix_world@v.co for v in m.vertices]
  f=[tuple(v.vertices) for v in m.polygons]
  box=tuple((min(p[k] for p in pts),max(p[k] for p in pts)) for k in range(3))
  return box,BVHTree.FromPolygons(pts,f),pts
 finally:e.to_mesh_clear()
def context(o,d):
 e=o.evaluated_get(d)
 if e.hide_render:return None
 box=[e.matrix_world@V(q) for q in e.bound_box]
 return tuple((min(p[k] for p in box),max(p[k] for p in box)) for k in range(3))
def aabb(a,c):return all(-1e-6<=min(z,b)-max(l,y) for (l,z),(y,b) in zip(a,c))
rt=[]
fails=[]
start=time.monotonic();hall={}
for f in range(172,221):
 S.frame_set(f);d=b.context.evaluated_depsgraph_get()
 if not hall:hall={k.name:fit(k,d) for k in walls if not k.evaluated_get(d).hide_render}
 M={n:fit(o,d) for o,n in critical}
 P=M[keys[-1]]
 touches={};fore={};n=[];deps={}
 mins={k:round(M[k][0][2][0],6) for k in keys}
 for name,(B,T,_) in M.items():
  for wal,(bb,tt,_) in hall.items():
   if aabb(B,bb):
    n0=len(T.overlap(tt))
    if n0:n.append([name,wal,n0])
  if name==keys[-1]:continue
  if aabb(B,P[0]):
   count=len(T.overlap(P[1]))
   if 'Hand | sculpt' in name:
    touches[name]=count
   elif count:fore[name]=count
 for hand in ['Left Hand | sculpt','Right Hand | sculpt']:
  distance=min(h[3] for q in M[hand][2][::11] if (h:=P[1].find_nearest(q))[3] is not None)
  deps[hand]=float(distance)
 if n or fore or any(x<.036-1e-4 for x in mins.values()) or not any(touches.values()):
  fails.append([f,n,fore,mins,touches])
 rt.append(dict(blender_frame=f,output_ordinal=f-1,source_ordinal=2*(f-1),actual_mesh_floor_min=mins,
                ground_or_architecture_intersections=n,nonpalm_toy_intersections=fore,pusher_contact_triangles=touches,actual_palm_to_toy_nearness=deps,
                stable_older_world_root=list(O['Redhead'].matrix_world.translation),actual_dad_world_root=list(O['DAD | R6'].matrix_world.translation),
                toy_world=list(O['P01 unique carry-size fire engine'].matrix_world.translation)))
j=Path(sys.argv[-1]);j.write_text(json.dumps(dict(actual_native_sha256=hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),direct_actual_visible_physical_test_scope=[171,219],
rows=rt,failures=fails,seconds=round(time.monotonic()-start,3)),indent=2)+'\n')
print('R26 true active prone clearances, frame count',len(rt),'failure frame count',len(fails), 'latest fail tails',fails[-4:])

if fails:raise SystemExit('Actual DAD/toy/observer/floor contact fail; no runner job admission')
