"""Independent local BVH checks for V2 pivot deltas and their attached props.
No geometry, ownership, scale, rest pivot or support root is changed.
"""
from mathutils import Vector as V, Quaternion as Q, Matrix
from mathutils.bvhtree import BVHTree
import math,bpy as b
skipdef=('ribbon','stain','screen label','sweat','spark','note','glint','symbol','ring','raindrop')
_cache={}
def visible(o):
 if o.hide_render or any(k in o.name.lower() for k in skipdef):return False
 return not any(p.hide_render for p in lineage(o))
def lineage(o):
 p=o.parent
 while p:
  yield p;p=p.parent
def bounds(o):
 mw=o.matrix_world
 ll=[mw@V(v) for v in o.bound_box]
 return tuple((min(v[j] for v in ll),max(v[j] for v in ll)) for j in range(3))
def overlap(a,z):
 return all(m0>k1+.001 and m1>k0+.001 for (k0,m0),(k1,m1) in zip(a,z))
def tree(o):
 key=(o.name,tuple(round(float(v),5) for row in o.matrix_world for v in row))
 if key not in _cache:
  m=o.data; vs=[o.matrix_world@v.co for v in m.vertices];fs=[tuple(p.vertices) for p in m.polygons]
  if len(_cache)>8000:_cache.clear()
  _cache[key]=BVHTree.FromPolygons(vs,fs)
 return _cache[key]
def contacts(candidates,moving,role,part):
 moving_set={o.name for o in moving};trees={}
 result=set()
 for x in moving:
  xb=bounds(x) 
  for q,qb in candidates:
   if q.name in moving_set:continue
   if q.name==role+' | Torso' and x.name==role+' | '+part:continue  # original stock shoulder hinge.
   if q.name==role+' | Head' and part=='Head':continue
   if not overlap(xb,qb):continue
   if tree(x).overlap(tree(q)):result.add((x.name,q.name))
 return result
def solve(scene,role,part,angle,twist=0.):
 """Draw arm/head around its real original pivot; return accepted fraction and exact prior basis."""
 pivot=b.data.objects.get(role+' '+part)
 if not pivot:return None
 orig=pivot.matrix_basis.copy();moving=[o for o in pivot.children_recursive if o.type=='MESH' and visible(o)]
 if not moving:return None
 bo=[bounds(x) for x in moving]
 envelope=tuple((min(a[i][0] for a in bo)-1.45,max(a[i][1] for a in bo)+1.45) for i in range(3))
 candidates=[]
 keep={m.name for m in moving}
 for o in scene.objects:
  if o.type!='MESH' or o.name in keep or not visible(o):continue
  bb=bounds(o)
  if overlap(envelope,bb):candidates.append((o,bb))
 baseline=contacts(candidates,moving,role,part);loc,q,scale=orig.decompose()
 for a in (1.,.80,.60,.40,.20):
  p=Q((0,0,1),math.radians(twist*a))@q@Q((1,0,0),math.radians(angle*a))
  pivot.matrix_basis=Matrix.LocRotScale(loc,p,scale);b.context.view_layer.update()
  x=contacts(candidates,moving,role,part)-baseline
  if not x:return pivot,orig,{'part':pivot.name,'candidate_degrees':[angle,twist],'accepted_fraction':a,'new_mesh_intersections':[]}
 pivot.matrix_basis=orig;b.context.view_layer.update()
 return pivot,orig,{'part':pivot.name,'candidate_degrees':[angle,twist],'accepted_fraction':0.,'new_mesh_intersections':[]}

def ground_shift(s,role,delta):
 """Set a new static blocking mark at a cut, not a gliding animation.
 Old/full proposed broadphase includes original stock actor, props/hair and solid environment.
 Retain actual tabletop/floor support height at both original feet.
 """
 root=next((o for o in s.objects if o.get('cast_id')=='TCH-'+role.upper()),None)
 if not root:return None
 orig=root.matrix_basis.copy()
 floor=next((o for o in s.objects if 'Office deep red real carpet floor' in o.name and o.type=='MESH'),None)
 if floor is None:return None
 ftree=tree(floor)
 moving=[o for o in root.children_recursive if o.type=='MESH' and visible(o)]
 if not moving:return None
 def feet():
  hits=[]
  for part in ('Left Leg','Right Leg'):
   q=b.data.objects.get(role+' | '+part)
   if not q:return []
   bb=bounds(q);x,y=(bb[0][0]+bb[0][1])/2,(bb[1][0]+bb[1][1])/2;z=bb[2][0]
   p,n,ind,dist=ftree.ray_cast(V((x,y,z+.12)),V((0,0,-1)),.30)
   hits.append((floor.name if p is not None else None,z-float(p.z) if p is not None else None))
  return hits
 fs=feet()
 if not len(fs)==2 or any(name is None or gap is None or not -.010<=gap<=.050 for name,gap in fs):return None
 bo=[bounds(x) for x in moving];e=tuple((min(a[i][0] for a in bo)-1.6,max(a[i][1] for a in bo)+1.6) for i in range(3)); cand=[]
 keep={x.name for x in moving}
 for o in s.objects:
  if o.type!='MESH' or o.name in keep or not visible(o):continue
  bb=bounds(o)
  if overlap(e,bb):cand.append((o,bb))
 prior=contacts(cand,moving,role,'Actor');delta=V(delta)
 # Per source role always use the SAME desired mark across this entire isolated memory cut.
 root.location+=delta;b.context.view_layer.update(); now=feet()
 coll=contacts(cand,moving,role,'Actor')-prior
 if coll or len(now)!=2 or any(o!=n or b is None or abs(b-a)>.010 for (o,a),(n,b) in zip(fs,now)):
  root.matrix_basis=orig;b.context.view_layer.update()
  return root,orig,{'part':'new memory actor blocking mark','accepted_delta':[0,0,0],'floor_before':fs,'floor_after':now,'rejected_collisions':sorted(coll)}
 return root,orig,{'part':'new memory actor blocking mark','accepted_delta':list(delta),'floor_before':fs,'floor_after':now,'new_mesh_intersections':[]}
