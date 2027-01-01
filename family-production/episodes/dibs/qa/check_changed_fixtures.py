"""Check every visible cast mesh vs every refitted set piece in every native pose. No render."""
import bpy as b,math,hashlib,json,sys
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
s=b.context.scene;P=Path(b.data.filepath).parent;inv=json.loads((P/'inventory.json').read_text());actors=[r['object']for a in inv['actors'].values()for r in a['parts']if s.objects[r['object']].type=='MESH'];fixed=[o.name for o in s.objects if o.type=='MESH'and o.name.startswith(('Living.Sofa','Living.North.','Living.BelowWindow','Living.WindowLintel','Living.DoorLintel','Living.window','Living.Windowsill','Living.Clock','Interior.','AdjacentHall.','Exterior.WindowYard','Exterior.ClearBlueSky'))]
def bounds(o):
 p=[o.matrix_world@V(a) for a in o.bound_box];return [(min(x[i]for x in p),max(x[i]for x in p))for i in range(3)]
def mesh(o):
 m=o.to_mesh();p=[o.matrix_world@v.co for v in m.vertices];q=[list(x.vertices)for x in m.polygons];o.to_mesh_clear();return p,BVHTree.FromPolygons(p,q)
def contains(p,tr):
 a,n,i,dist=tr.find_nearest(p);return a is not None and dist>.0001 and (p-a).dot(n) < -1e-4
sc=0;tc=0;bad=[];support=[];frozen={}
for k in range(114):
 s.frame_set(k+1);d=b.context.evaluated_depsgraph_get()
 for n in actors:
  a=s.objects[n].evaluated_get(d)
  if a.hide_render:continue
  A=bounds(a);pa=at=None
  for x in fixed:
   o=s.objects[x].evaluated_get(d)
   if x not in frozen:frozen[x]=(bounds(o),mesh(o))
   B,(po,bt)=frozen[x];sc+=1
   if any(ma<mi2-1e-5 or ma2<mi-1e-5 for (mi,ma),(mi2,ma2) in zip(A,B)):continue
   tc+=1
   if at is None:pa,at=mesh(a)
   ov=at.overlap(bt);pi=sum(contains(p,bt)for p in pa) if not ov else 0
   if ov or pi:bad.append([k,n,x,len(ov),pi])
(P/'fresh-fixture-sweep.json').write_text(json.dumps(dict(native=hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),native_poses=114,all_visible_pair_tests=sc,aabb_candidates=tc,all_refitted_mesh_names=fixed,residual_pairs=bad),indent=1));print('actual',sc,tc,'residuals',len(bad),bad[:3]);assert not bad,'actor intersects refitted native set'
