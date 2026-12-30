"""Exact rigid evaluated geometry/relative collision cache, not sparse QA.
No sampling across frames: unchanged object world mesh state reuses actual
BVH result; any changed state is evaluated, including containment."""
from mathutils.bvhtree import BVHTree
from guard import world_polygon,bbox,zone,inside
from itertools import combinations
from collections import Counter
from mathutils import Vector as V
class RigidNativeGuard:
 def __init__(self):
  self.ob={};self.pair={};self.stats={'new_mesh_evaluation':0,'same_mesh_reused':0,'new_pair_evaluation':0,'same_pair_reused':0};self.frame=0
 def state(self,o,de):
  # Pinned rigid meshes and static geometric modifiers. No deform/shape key
  # assumption for unknown object: deliberately reevaluate every frame.
  e=o.evaluated_get(de);fixed=not o.data.shape_keys and not o.data.animation_data and all(m.type in ('BEVEL','WEIGHTED_NORMAL','TRIANGULATE','SOLIDIFY','SUBSURF','NORMAL_EDIT','EDGE_SPLIT') for m in o.modifiers)
  k=(o.data.as_pointer(),tuple(v for r in e.matrix_world for v in r),tuple((m.type,m.show_render,m.show_viewport)for m in o.modifiers),None if fixed else self.frame)
  old=self.ob.get(o.name)
  if old is not None and old[0]==k:
   self.stats['same_mesh_reused']+=1;return old
  vv,pp=world_polygon(o,de);q=[k,vv,pp,bbox(vv)if vv and pp else None,None,None,None];self.ob[o.name]=q;self.stats['new_mesh_evaluation']+=1;return q
 def tree(self,q):
  if q[4] is None:q[4]=BVHTree.FromPolygons(q[1],q[2],all_triangles=False,epsilon=0)
  return q[4]
 def closed(self,q):
  if q[5] is None:
   # Weld coincident seam vertices for connectivity/closure only. If no
   # surface intersection, a connected component cannot enter a true closed
   # solid without crossing its surface. One interior sample per component
   # is sufficient for containment; keep three deterministic points where
   # a boundary representative could otherwise be ambiguous.
   pos=[tuple(round(v,6)for v in p)for p in q[1]];cnt=Counter();parent={}
   def find(a):
    parent.setdefault(a,a)
    while parent[a]!=a:
     parent[a]=parent[parent[a]];a=parent[a]
    return a
   def union(a,z):
    a,z=find(a),find(z)
    if a!=z:parent[z]=a
   for p in q[2]:
    for a,z in zip(p,p[1:]+p[:1]):
     a,z=pos[a],pos[z]
     if a!=z:cnt[tuple(sorted((a,z)))]+=1;union(a,z)
   q[5]=bool(cnt) and all(v==2 for v in cnt.values())
   groups={}
   for i,pt in enumerate(pos):groups.setdefault(find(pt),[]).append(i)
   q[6]=[q[1][i]for gg in groups.values()for i in sorted(set([gg[0],gg[len(gg)//2],gg[-1]]))]
  return q[5]
 def contain(self,target,other):
  if not self.closed(target):return False
  T=self.tree(target);bb=target[3];self.closed(other)
  for pt in other[6]:
   if not all(a+1e-4<pt[k]<z-1e-4 for k,(a,z)in enumerate(bb)):continue
   nearest,*_,dist=T.find_nearest(pt)
   if nearest is None or dist<1e-4:continue
   hits=0
   for dv in ((.9417,.2714,.2033),(.2817,.9032,.3271),(.314,.183,.931)):
    v=V(dv).normalized();o=pt.copy();n=0
    while n<48:
     p,*_=T.ray_cast(o,v)
     if p is None:break
     n+=1;o=p+v*.00011
    hits+=int(n%2==1)
   if hits>=2:return True
  return False
 def compare(self,a,x,z,y,tol):
  if x[3] is None or y[3] is None:return None
  key=(a.name,z.name,tol);state=(x[0],y[0]);old=self.pair.get(key)
  if old is not None and old[0]==state:self.stats['same_pair_reused']+=1;return old[1]
  ov=zone(x[3],y[3]);out=None
  if min(ov)>tol:
   j,k=self.tree(x),self.tree(y);v=j.overlap(k)
   if v or self.contain(y,x) or self.contain(x,y):out=(list(ov),len(v))
  self.pair[key]=(state,out);self.stats['new_pair_evaluation']+=1;return out
 def union_bounds(self,rows):
  bounds=[q[3]for _,q in rows if q[3] is not None]
  return tuple((min(b[k][0]for b in bounds),max(b[k][1]for b in bounds))for k in range(3)) if bounds else None
 def scene(self,de,actors,solids,scope,tol=.007):
  self.frame=scope;groups={}
  for r,o in actors:groups.setdefault(r,[]).append((o,self.state(o,de)))
  ss=[(o,self.state(o,de))for o in solids];out=[]
  for r,aa in groups.items():
   broad=self.union_bounds(aa)
   if broad is None:continue
   near=[(o,q)for o,q in ss if q[3] is not None and min(zone(broad,q[3]))>tol]
   for o,a in aa:
    for p,z in near:
     if p==o:continue
     hit=self.compare(o,a,p,z,tol)
     if hit:out.append(dict(actor=r,part=o.name,forbidden_solid=p.name,broad_overlap=hit[0],surface_pairs=hit[1],scope=scope))
  return out
 def cross(self,de,actors,scope,tol=.007):
  self.frame=scope;groups={}
  for r,o in actors:groups.setdefault(r,[]).append((o,self.state(o,de)))
  bounds={r:self.union_bounds(aa)for r,aa in groups.items()};out=[]
  for (r,aa),(q,zz)in combinations(groups.items(),2):
   if bounds[r] is None or bounds[q] is None or min(zone(bounds[r],bounds[q]))<=tol:continue
   for o,a in aa:
    for p,z in zz:
     hit=self.compare(o,a,p,z,tol)
     if hit:out.append(dict(a=r,part_a=o.name,b=q,part_b=p.name,overlap=hit[0],surface_pairs=hit[1],frame=scope))
  return out
