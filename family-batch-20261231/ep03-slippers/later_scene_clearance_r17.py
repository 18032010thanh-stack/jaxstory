"""Actual evaluated limb/solid clearance within already authored V1.1 later ranges.
Rank existing control rotations only; no protected rig, mesh, UV, identity, source-clock or first scene edits."""
import bpy as b,sys,json,itertools,math
from pathlib import Path
from mathutils import Vector as V,Matrix,Euler
from mathutils.bvhtree import BVHTree
S=b.context.scene;O=S.objects;out=Path(sys.argv[-1]);assert S.frame_end==1180 and not out.exists()
def pts(ob,d):
 e=ob.evaluated_get(d);me=e.to_mesh()
 try:return [e.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]
 finally:e.to_mesh_clear()
def tree(v,p):
 return BVHTree.FromPolygons(v,p), ([min(x[j] for x in v) for j in range(3)],[max(x[j] for x in v) for j in range(3)])
def ov(tr,lo,hi):
 a,(aa,bb)=tr
 if any(aa[i]>=hi[i] or bb[i]<=lo[i] for i in range(3)):return None
 return a
def current(f):S.frame_set(f);b.context.view_layer.update()
def rem(arm,fa,fz):
 for fc in arm.animation_data.action.fcurves:
  if fc.data_path=='rotation_euler':
   for i in reversed(range(len(fc.keyframe_points))):
    p=fc.keyframe_points[i]
    if fa<=p.co[0]<=fz:fc.keyframe_points.remove(p,fast=True)
   fc.update()
def key(arm,f,rot):
 arm.rotation_euler=rot;arm.keyframe_insert('rotation_euler',frame=f);b.context.view_layer.update()
def rad(x):return math.radians(x)
def norm(a):return math.atan2(math.sin(a),math.cos(a))
def dist(a,z):return sum(norm(a[i]-z[i])**2 for i in range(3))
def fit(f,arm,mesh,solid_names,base,prev,prefer_raise):
 d=b.context.evaluated_depsgraph_get()
 vp,poly=pts(mesh,d);inv=arm.matrix_world.inverted();vl=[inv@v for v in vp]
 transf=arm.matrix_world@arm.matrix_basis.inverted()
 solids=[]
 for prefix in solid_names:
  for o in S.objects:
   if o.type=='MESH' and not o.hide_render and o.name.startswith(prefix):
    vp,p=pts(o,d);solids.append((o.name,tree(vp,p)))
 def chk(v):
  w=transf@Matrix.LocRotScale(arm.location,Euler(v,'XYZ'),arm.scale)
  vv=[w@x for x in vl];tr,(lo,hi)=tree(vv,poly)
  return not any((q:=ov(t,lo,hi)) and tr.overlap(q) for n,t in solids)
 choices=[base]
 if prev is not None:choices += [tuple(base[i]+prev[i] for i in range(3))]
 ds=(-10,-20,-30,-40,-50,-60,-75,-90,0,10,25,45,65)
 ys=(0,-10,10,-20,20,-35,35,-55,55,75,-75)
 zs=(0,-10,10,-25,25,-45,45)
 if prefer_raise:ds=(-8,-15,-25,-35,-45,-60,-80,0,10,25)
 for a,c,e in itertools.product(ds,ys,zs):
  # Require actual meaningful departure, stationary native no-collision base prevails.
  choices.append((base[0]+rad(a),base[1]+rad(c),base[2]+rad(e)))
 def cost(v):
  delta=tuple(norm(v[i]-base[i]) for i in range(3))
  return dist(v,base)+(0 if prev is None else .48*dist(delta,prev)) + (.22*max(0,delta[0])**2 if prefer_raise else 0)
 for v in sorted(choices,key=cost):
  if chk(v):return v,True
 return base,False
ranges=[
 ('Mom','Right',164,190,('Family wrapping table top','Family wrapping table leg'),True,184,'Mint knit scarf Mom folds'),
 ('Grandma','Right',191,230,('Family wrapping table top','Family wrapping table leg'),True,222,'Grandma knit socks in actual hand'),
 ('Grandma','Left',191,230,('Family wrapping table top','Family wrapping table leg'),True,-1,None),
 ('Brother','Right',231,264,('Family wrapping table top','Family wrapping table leg'),True,256,'Brother unexpected real sandwich'),
 ('Mom','Right',349,356,('Closet matching folding door','Closet visible shelf'),False,-1,None),
 ('Mom','Left',404,415,('Closet matching folding door','Closet visible shelf'),False,-1,None),
 ('Mom','Right',1051,1088,('Wrapped Dad front','Wrapped Dad left','Wrapped Dad right','Wrapped Dad back'),False,-1,None)
]
report=[]
for role,side,fa,fz,solids,raising,release,prop in ranges:
 arm=O[role+' '+side+' Arm'];mesh=O[role+' | '+side+' Arm'];base={}
 for f in range(fa,fz+1):current(f);base[f]=tuple(arm.rotation_euler)
 rem(arm,fa,fz);prev=(0,0,0)
 for f in range(fa,fz+1):
  current(f);arm.rotation_euler=base[f];b.context.view_layer.update()
  # Candidate orientation uses only actual native limb control; hard contact release cannot gratuitously change.
  choice,ok=fit(f,arm,mesh,solids,base[f],prev,raising)
  offset=tuple(norm(choice[i]-base[f][i]) for i in range(3));key(arm,f,choice)
  if prop and f<=release:
   p=O[prop];p.location=arm.matrix_world@V((.5,0,-1.437));p.keyframe_insert('location',frame=f)
  if max(abs(x) for x in offset)>.001 or not ok:report.append({'frame':f,'role':role,'side':side,'delta_deg':[round(math.degrees(x),2) for x in offset],'collision_free_candidate':ok})
  if (release==f or (role=='Mom' and side=='Right' and f==349)) and max(abs(x) for x in offset)>.001:
   raise RuntimeError(f'Unexpected exact semantic hand anchor change {role}/{f}; revisit body/contact')
  prev=offset
S.frame_set(0);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True,relative_remap=False)
out.with_suffix('.clearance.json').write_text(json.dumps({'scope':'actual native rotation-only candidate changes, full evaluated and independent visual approval pending','poses':report},indent=2)+'\n')
print('Existing native control rotations adjusted:',len(report),'unresolved:',sum(not a['collision_free_candidate'] for a in report))
