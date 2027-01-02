"""Exact named full source geometry, no render, no stage approval."""
import bpy as b,sys,json,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
s=b.context.scene;o=s.objects;dg=b.context.evaluated_depsgraph_get();pairs=[]
for a in ['Brother | Right Arm','Brother | Right Leg','Brother | Torso','Right Arm | sculpt']:
 for e in ['bedroom side wall.001','outer bedroom side wall 1']:pairs.append((a,e))
for a in ['Mom | Left Arm','Mom | Right Arm']:
 for e in ['ivory thermometer body','thermometer bulb']:pairs.append((a,e))
for a in ['Redhead | Right Leg','Redhead | Left Leg','Left Leg | sculpt','Right Leg | sculpt']:
 for e in ['bound rug linen','rug center']:pairs.append((a,e))
# Mesh surface true world vertices. Named box walls are convex solids; nearest oriented surface sign meaningful.
def mesh(n):
 z=o[n].evaluated_get(dg);m=z.to_mesh();pts=[z.matrix_world@p.co for p in m.vertices];f=[tuple(x.vertices)for x in m.polygons];tree=BVHTree.FromPolygons(pts,f);z.to_mesh_clear();return pts,tree
rows=[]
thermal={};ther=[z for z in o if 'thermometer' in z.name.lower() and z.type=='MESH'];assert len(ther)==7
for k in range(184):
 s.frame_set(k+1);thermal[k]=[z.name for z in ther if not z.hide_render]
for k in range(61,184):
 s.frame_set(k+1);items={n:mesh(n)for n in {n for p in pairs for n in p}};rec={}
 for a,e in pairs:
  if o[a].hide_render or o[e].hide_render:continue
  va,at=items[a];ve,et=items[e];cnt=len(at.overlap(et));inside=[]
  for p in va:
   x,v,i,h=et.find_nearest(p)
   if x is not None and (p-x).dot(v)<-.0001:inside.append(h)
  if cnt:
   rec[a+' / '+e]={'true_pairs':cnt,'inside_vertices':len(inside),'max_inside_nearest_depth':max(inside,default=0),'actor_x':[min(x.x for x in va),max(x.x for x in va)],'art_x':[min(x.x for x in ve),max(x.x for x in ve)]}
 rows.append({'k':k,'contacts':rec})
Path(sys.argv[-1]).write_text(json.dumps({'native':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'rows':rows,'source_thermometer_visible':thermal},separators=(',',':')))
