"""Run on freshly staged R02-equivalent native BEFORE submission. Fix actual landing and R6 foot contacts; no render."""
import bpy as b, pathlib,math,json,os
from mathutils import Vector,Euler,Matrix
P=pathlib.Path.cwd();S=b.context.scene; J=P/'job';J.mkdir(exist_ok=True)
actors=['Mom','Redhead'];d=b.context.evaluated_depsgraph_get();results=[]
# F47..70 is AFTER the stairs: translate Mom, the germ, and this shot's camera together to the actual free landing.
for f in range(47,71):
 S.frame_set(f)
 for name in ['Mom','sick.germ.callback','S05 story camera']:
  o=S.objects[name];o.location.x+=4.8;o.keyframe_insert('location',frame=f)
# Phase-specific actual stand and swing toe geometry projected against candidate surfaces, not self-hitting whole-scene rays.
def surfaces(f):
 if f<47:objs=[o for o in S.objects if o.name.startswith(('stair tread cap','room subfloor'))]
 elif f<71:objs=[o for o in S.objects if o.name.startswith(('stair tread cap','room subfloor','floorboard'))]
 else:objs=[S.objects['passage floor']]
 ret=[]
 for o in objs:
  ev=o.evaluated_get(d);vs=[ev.matrix_world@Vector(q) for q in ev.bound_box];ret.append((ev,ev.matrix_world.inverted(),[min(q.x for q in vs),max(q.x for q in vs),min(q.y for q in vs),max(q.y for q in vs),max(q.z for q in vs)]))
 return ret
def gap(foot,m,surfs):
 lowest=999.;pbest=None
 for v in foot.data.vertices:
  p=m@v.co;h=None
  for ob,inv,bb in surfs:
   if not(bb[0]-.00001<=p.x<=bb[1]+.00001 and bb[2]-.00001<=p.y<=bb[3]+.00001):continue
   hit,u,_,_=ob.ray_cast(inv@Vector((p.x,p.y,bb[4]+.1)),inv.to_3x3()@Vector((0,0,-1)))
   if hit:z=(ob.matrix_world@u).z;h=z if h is None else max(h,z)
  if h is None:continue
  near=p.z-h
  if near<lowest:lowest=near;pbest=(*p,)
 return lowest,pbest
for f in [*range(1,71),*range(103,135)]:
 S.frame_set(f);sur=surfaces(f)
 for w in (['Mom'] if f<=70 else ['Redhead','Mom']):
  root=S.objects[w]
  if f<47:j=min(4,(f-1)//9);u=(f-1)/9-j
  elif f<=70:j=0;u=0.
  else:phase=(f-103)/7.75+(.5 if w=='Mom' else 0.);j=int(phase);u=phase-j
  stand='Left' if j%2==0 else 'Right';swing='Right' if j%2==0 else 'Left'
  base=S.objects[w+' | '+stand+' Leg'];gap0,_=gap(base,base.matrix_world,sur)
  # Positive tolerance small enough not to float visibly while avoiding numeric intersections.
  zdelta=.004-gap0
  if abs(zdelta)>.16:raise ValueError((f,w,'unexpected support assignment',gap0))
  root.location.z+=zdelta;root.keyframe_insert('location',frame=f);b.context.view_layer.update()
  sw=S.objects[w+' | '+swing+' Leg'];pivot=sw.parent;orig=pivot.rotation_euler.copy();base_sw=sw.matrix_world.copy()
  oldgap,_=gap(sw,base_sw,sur);target=(.003 if f in [1,46] or f in range(47,71) or min(u,1-u)<.045 else min(.055,.2*math.sin(math.pi*u)))
  best=None
  # Rotation only: no changes to joint locations, rest lengths, mesh, actor scale or skin.
  for cost,a,lat in sorted((abs(a)*1.6+abs(lat),a,lat) for a in (0,-2,2,-4,4,-7,7,-12,12,-19,19) for lat in (0,3,-3,6,-6,10,-10,15,-15,21,-21,28,-28,36,-36)):
   if oldgap>=target-.001:best=(orig,oldgap);break
   ro=orig.copy();ro.x+=math.radians(a);ro.y+=math.radians(lat)*(1 if swing=='Right' else -1)
   m=pivot.parent.matrix_world@pivot.matrix_parent_inverse@Matrix.Translation(pivot.location)@ro.to_matrix().to_4x4()@Matrix.Diagonal(Vector((*pivot.scale,1)))@sw.matrix_local
   g,_=gap(sw,m,sur)
   if g>=target-.0005:best=(ro,g);break
  if best is None:
   raise ValueError((f,w,'no valid collision-free swing',oldgap,target))
  pivot.rotation_euler=best[0];pivot.keyframe_insert('rotation_euler',frame=f)
  results.append(dict(f=f,actor=w,stance=stand,z_fix=zdelta,swing_delta_deg=[round(math.degrees(best[0][i]-orig[i]),5) for i in range(3)],predicted_swing_min=best[1],requested_swing_min=target))
S.frame_set(1); b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(J/'native.blend'),compress=True)
(J/'gait-adjustments.json').write_text(json.dumps(results,indent=1));print('corrected placements',len(results))
