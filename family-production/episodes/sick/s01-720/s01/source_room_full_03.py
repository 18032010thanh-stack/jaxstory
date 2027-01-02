"""Whole source room enclosure + actual actor plantar support on source-owned floor/rug. Actual named geometry, no rendering."""
import bpy as b,sys,json,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
s=b.context.scene;o=s.objects;dg=b.context.evaluated_depsgraph_get();dst=Path(sys.argv[-1]);W=['bedroom side wall.001','outer bedroom side wall 1','bedroom side wall','outer bedroom side wall -1','blue wall north','back room return','upper blue wall','ceiling over entire bedroom','bedroom extended maple subfloor','room subfloor'];F=['bedroom extended maple subfloor','room subfloor','bound rug linen','rug center']+[z.name for z in o if z.name.startswith('floorboard ') and z.location.x>-20]
def tree(names):
 vv=[];pp=[];labels=[]
 for n in names:
  z=o[n].evaluated_get(dg);m=z.to_mesh();a=len(vv);vv.extend(z.matrix_world@q.co for q in m.vertices);pp.extend(tuple(a+i for i in q.vertices)for q in m.polygons);labels.extend([n]*len(m.polygons));z.to_mesh_clear()
 return BVHTree.FromPolygons(vv,pp),labels
wall,labels=tree(W);floor,flabel=tree(F);rows=[];feet={who:[side+' Leg | sculpt'if who=='Dad'else who+' | '+side+' Leg'for side in ('Left','Right')]for who in ('Redhead','Dad','Brother','Grandpa','BabySister')};M=13;N=23
for k in range(32,184):
 s.frame_set(k+1);c=s.camera;v=c.data.view_frame(scene=s);lo=min(a.x for a in v);hi=max(a.x for a in v);bot=min(a.y for a in v);top=max(a.y for a in v);rot=c.matrix_world.to_quaternion();pos=c.matrix_world.translation;miss=[];hits={}
 for i in range(M):
  for j in range(N):
   direction=(rot@Vector((lo+(hi-lo)*(i+.5)/M,bot+(top-bot)*(j+.5)/N,v[0].z))).normalized();r=wall.ray_cast(pos,direction,100)
   if r[2]is None:miss.append([i,j])
   else:n=labels[r[2]];hits[n]=hits.get(n,0)+1
 support={}
 for who,names in feet.items():
  for n in names:
   z=o[n];
   if z.hide_render:continue
   e=z.evaluated_get(dg);m=e.to_mesh();p=[e.matrix_world@u.co for u in m.vertices];e.to_mesh_clear();low=min(t.z for t in p);bottom=[t for t in p if t.z-low<.01];v=[];lost=0
   for pt in bottom:
    r=floor.ray_cast(pt+Vector((0,0,2)),Vector((0,0,-1)),4)
    if r[2]is None:lost+=1;continue
    v.append([round(pt.z-r[0].z,7),flabel[r[2]]])
   support[n]={'gaps':[min(t[0]for t in v),max(t[0]for t in v)]if v else None,'uncovered_sole_samples':lost,'floor_objects':sorted(set(t[1]for t in v)),'n':len(bottom)}
 rows.append({'k':k,'uncovered_camera_rays':miss,'room_hits':hits,'physical_sole':support})
Path(sys.argv[-1]).write_text(json.dumps({'native':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'room_rays_per_frame':M*N,'rows':rows},separators=(',',':')))
