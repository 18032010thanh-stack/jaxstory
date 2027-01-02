"""Reopen exact current final local S06 native; full source-specific standing support plus actual hard wall clearance. No rendering or automatic stage approval."""
import bpy as b,sys,json,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
J=Path(b.data.filepath).parent;out=Path(sys.argv[-1]);s=b.context.scene;o=s.objects;dg=b.context.evaluated_depsgraph_get();inv=json.loads((J/'inventory.json').read_text());N=hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest();assert s.frame_start==1 and s.frame_end==166
wallnames=[n for n in inv['art']if n.startswith(('living side return','living side rear seam','green living','living full connected','living high header','living-room pale ceiling','sash','garden wall','continuous living upper','lit garden lower','curtain rod','garden fence')) and o[n].type=='MESH'];floor=[n for n in inv['art']if n.startswith('floorboard ')or n=='room subfloor'];assert len(wallnames)>=16 and len(floor)>90
owners=['NightStripeFather','OldStarNeighbor','PolkaNeighbor','StripeNeighborKid'];front=['Mom','Redhead'];allowed=set()
def coll(c,ok=True):
 ok=ok and not c.hide_render
 if ok:allowed.update(z.name for z in c.objects)
 for q in c.children:coll(q,ok)
coll(s.collection)
def tree(names):
 v=[];f=[];labels=[]
 for n in names:
  z=o[n].evaluated_get(dg);m=z.to_mesh();a=len(v);v.extend(z.matrix_world@q.co for q in m.vertices);f.extend(tuple(a+i for i in q.vertices)for q in m.polygons);labels.extend([n]*len(m.polygons));z.to_mesh_clear()
 bv=BVHTree.FromPolygons(v,f);box=tuple(min(q[i]for q in v)for i in range(3))+tuple(max(q[i]for q in v)for i in range(3));return bv,labels,box
walls={n:tree([n])for n in wallnames};supports={w:tree(['window porch level for '+w]) if w in owners else tree(floor)for w in owners+front};rows=[]
def overlap(x,y):return not any(x[i]>y[i+3]+.000001 or y[i]>x[i+3]+.000001 for i in range(3))
def bbox(z):
 v=[z.matrix_world@Vector(p)for p in z.bound_box];return tuple(min(q[i]for q in v)for i in range(3))+tuple(max(q[i]for q in v)for i in range(3))
for k in range(1041,1207):
 s.frame_set(k-1040);support={};wrong=[];visible={}
 for w,aa in inv['actors'].items():
  objects=[o[x['object']].evaluated_get(dg)for x in aa['parts']if o[x['object']].type=='MESH' and x['object']in allowed and not o[x['object']].evaluated_get(dg).hide_render];visible[w]=len(objects)
  # Real room/porch solid intersections, excluding actual intended foot support art.
  for z in objects:
   x=bbox(z);poss=[n for n,(T,_,y)in walls.items()if overlap(x,y)]
   if not poss:continue
   t,_,_=tree([z.name])
   for n in poss:
    num=len(t.overlap(walls[n][0]))
    if num:wrong.append([w,z.name,n,num])
  if w in supports and ((w in owners and 1075<=k<=1200)or(w in front and 1147<=k<=1200)):
   T,labels,_=supports[w]
   for side in ('Left','Right'):
    n=w+' | '+side+' Leg';z=o[n].evaluated_get(dg);assert not z.hide_render;m=z.to_mesh();v=[z.matrix_world@x.co for x in m.vertices];z.to_mesh_clear();low=min(q.z for q in v);vv=[q for q in v if q.z-low<.01];lost=0;gap=[]
    for q in vv:
     r=T.ray_cast(q+Vector((0,0,1)),Vector((0,0,-1)),3)
     if r[2]is None:lost+=1
     else:gap.append([round(q.z-r[0].z,7),labels[r[2]]])
    support[n]={'min':min(t[0]for t in gap)if gap else None,'max':max(t[0]for t in gap)if gap else None,'lost':lost,'n':len(vv),'supports':sorted(set(t[1]for t in gap))}
 rows.append({'k':k,'support':support,'wrong_hard_walls':wrong,'visible_roles':visible})
out.write_text(json.dumps({'native':N,'wall_objects':wallnames,'floor_count':len(floor),'rows':rows},separators=(',',':')))
