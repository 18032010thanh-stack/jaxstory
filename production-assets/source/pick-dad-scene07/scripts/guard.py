"""Fast immutable cast and room-solid collision check. No renderer or add-on required.
Run in Blender after t=frame setup; object groups explicit. Re-run for each frame.
"""
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
import hashlib,struct

def mesh_identity(root,joint_groups):
 d=hashlib.sha256();d.update(root.get('story_role_id',root.name).encode())
 for j,ob in sorted(joint_groups,key=lambda p:p[0].name):
  assert ob.parent==j and j.parent==root,(root.name,j.name,ob.name)
  d.update(j.name.split(' ',1)[1].encode() if ' ' in j.name else j.name.encode())
  d.update(struct.pack('<6d',*j.location,*j.scale))
  for v in ob.data.vertices:d.update(struct.pack('<3d',*v.co))
  for p in ob.data.polygons:d.update(struct.pack('<I'+'I'*len(p.vertices),len(p.vertices),*p.vertices))
 return d.hexdigest()

def world_polygon(ob,depsgraph):
 e=ob.evaluated_get(depsgraph);M=e.matrix_world;m=e.to_mesh()
 coords=[M@v.co for v in m.vertices]; polys=[tuple(p.vertices) for p in m.polygons]
 e.to_mesh_clear()
 return coords,polys

def bbox(P):return tuple((min(p[k] for p in P),max(p[k] for p in P)) for k in range(3))
def zone(A,B):return tuple(min(a[1],b[1])-max(a[0],b[0]) for a,b in zip(A,B))
def inside(BVH,p):
 # Explicit point containment detects a costume wholly embedded in geometry (no intersecting triangles).
 direction=V((.9417,.2714,.2033)).normalized();a=p.copy();count=0
 while count<24:
  hit,*_=BVH.ray_cast(a,direction)
  if hit is None:return count%2!=0
  a=hit+direction*.00011;count+=1
 return False

def scene_hits(depsgraph,actors,solids,scope_id,tol=.007):
 # actors: (immutable actor ID, mesh), solids: list of forbidden actual volume meshes.
 B={}
 def get(o):
  if o.name not in B:
   v,p=world_polygon(o,depsgraph);B[o.name]=[v,p,bbox(v),None] if v and p else [v,p,None,None]
  return B[o.name]
 def tree(q):
  if q[3] is None:q[3]=BVHTree.FromPolygons(q[0],q[1],all_triangles=False,epsilon=0)
  return q[3]
 hits=[]
 for rid,actor in actors:
  x=get(actor)
  if x[2] is None:continue
  for solid in solids:
   y=get(solid)
   if y[2] is None:continue
   if min(zone(x[2],y[2]))<=tol:continue
   j,k=tree(x),tree(y);pairs=j.overlap(k)
   if pairs or inside(k,x[0][0]) or inside(j,y[0][0]):
    hits.append(dict(actor=rid,part=actor.name,forbidden_solid=solid.name,broad_overlap=list(zone(x[2],y[2])),surface_pairs=len(pairs),scope=scope_id))
 return hits

def cross_cast_hits(depsgraph,actors,scope_id,tol=.007):
 """Distinct immutable people only; actual BVH contact and containment.
 No owner-approved hand/self-prop exception applies to another person's body.
 """
 from itertools import combinations
 rows=[]
 for rid,o in actors:
  v,p=world_polygon(o,depsgraph)
  if v and p:rows.append([rid,o,v,p,bbox(v),None])
 def tree(z):
  if z[5] is None:z[5]=BVHTree.FromPolygons(z[2],z[3],all_triangles=False,epsilon=0)
  return z[5]
 out=[]
 for x,y in combinations(rows,2):
  if x[0]==y[0]:continue
  ov=zone(x[4],y[4]);
  if min(ov)<=tol:continue
  j,k=tree(x),tree(y);pairs=j.overlap(k)
  if pairs or inside(k,x[2][0]) or inside(j,y[2][0]):out.append(dict(a=x[0],part_a=x[1].name,b=y[0],part_b=y[1].name,overlap=list(ov),surface_pairs=len(pairs),frame=scope_id))
 return out
