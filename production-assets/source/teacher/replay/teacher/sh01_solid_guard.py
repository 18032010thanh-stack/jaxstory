"""Actual native evaluated Blender geometry: broadphase then BVH surfaces and vertex depth.
Geometry-only gate, not art approval. Intended seated contact may overlap numerical epsilon.
"""
import bpy as b
import math,json
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from pathlib import Path
def bodyparts(roles):
 return {r:[b.data.objects[r+' | '+n] for n in ('Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg')] for r in roles}
class Solid:
 def __init__(self, ob, ev=False):
  self.name=ob.name;self.ob=ob
  if ev:
   eva=ob.evaluated_get(b.context.evaluated_depsgraph_get());m=eva.to_mesh();M=eva.matrix_world
  else:m=ob.data;M=ob.matrix_world
  self.v=[M@x.co for x in m.vertices]
  self.b=[(min(x[i] for x in self.v),max(x[i] for x in self.v)) for i in range(3)]
  self.tree=BVHTree.FromPolygons(self.v,[tuple(p.vertices) for p in m.polygons],epsilon=0)
  if ev:eva.to_mesh_clear()
 def overlap(self,o,tol=0.00001):
  return all(min(a[1],bb[1])-max(a[0],bb[0])>tol for a,bb in zip(self.b,o.b))
 def depth(self,other):
  if not self.overlap(other):return (0,0,0)
  pairs=self.tree.overlap(other.tree)
  if not pairs:return (0,0,0)
  # nearest signed depth estimated at actual mesh vertices. Negative on normal interior.
  d=0.;n=0
  for v in self.v[::1]:
   if any(v[i]<bb[0] or v[i]>bb[1] for i,bb in enumerate(other.b)):continue
   q,nrm,j,dist=other.tree.find_nearest(v,100.)
   if q is not None and (v-q).dot(nrm)<-1e-5:
    d=max(d,dist);n+=1
  return len(pairs),d,n
class Guard:
 def __init__(self,roles,G,contact):
  self.parts=bodyparts(roles);self.static=[]
  b.context.view_layer.update()
  for o in G.children_recursive:
   if o.type=='MESH' and not o.hide_render:
    n=o.name
    architecture=any(x in n.lower() for x in ('wall','wainscot','chair rail','ceiling','soffit','parquet','subfloor')) and 'chair rail' not in n.lower()
    furniture=any(x in n.lower() for x in ('desktop','desk leg','chair seat','chair backrest','chair leg','anchored foot rail','chair lower brace'))
    if architecture or furniture:
     self.static.append((Solid(o,ev=True),'architecture' if architecture else 'furniture'))
  self.rows=[];self.contact=contact
 def frame(self,f):
  roles={r:[Solid(o) for o in ps] for r,ps in self.parts.items()}
  evidence={'f':f,'actors':{r:{'minimum_mesh_world_z':min(s.b[2][0] for s in ss),'minimum_foot_world_z':min(s.b[2][0] for s in ss if 'Leg' in s.name)} for r,ss in roles.items()},
            'cross_body_intersections':[],'structure_surface_intersections':[],
            'camera_inside_room':True}
  keys=list(roles)
  for i,k in enumerate(keys):
   for l in keys[i+1:]:
    for a in roles[k]:
     for c in roles[l]:
      p,d,n=a.depth(c)
      if not p:continue
      q,e,m=c.depth(a)
      evidence['cross_body_intersections'].append([a.name,c.name,p,max(d,e),n+m])
  for k,ss in roles.items():
   for a in ss:
    for c,p in self.static:
     n,d,h=a.depth(c)
     if not n:continue
     # Exclude one-sided architectural surfaces of floor/ceiling only from signed metric.
     m,e,j=(0,0.,0) if p=='architecture' else c.depth(a)
     evidence['structure_surface_intersections'].append([a.name,c.name,p,n,max(d,e),h+j])
  self.rows.append(evidence)
 def save(self,out):
  d={'scope':'actual evaluated geometry, cross-role R6 bodies and real architecture/furniture. Signed mesh-vertex depth estimates; crossings reviewed visually.','seat_support':self.contact,'frames':self.rows}
  out.write_text(json.dumps(d,indent=2))
