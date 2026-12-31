from mathutils import Vector
from pathlib import Path
import bpy as b,math,json
from mathutils.geometry import intersect_line_plane
s=b.context.scene;j=Path(b.data.filepath).parent;art=json.loads((j/'inventory.json').read_text())['art'];out=[]
for f in range(1,135):
 s.frame_set(f);d=b.context.evaluated_depsgraph_get();c=s.camera.evaluated_get(d);w=c.matrix_world;origin=w.translation;cd=c.data;frame=cd.view_frame(scene=s);mx=sum(v.x for v in frame)/4;my=sum(v.y for v in frame)/4;mz=sum(v.z for v in frame)/4;dx=(max(v.x for v in frame)-min(v.x for v in frame))*.30;dy=(max(v.y for v in frame)-min(v.y for v in frame))*.30
 pts=[]
 for x,y in ((0,0),(1,1),(-1,1),(1,-1),(-1,-1)):
  ray=(w.to_quaternion()@Vector((mx+dx*x,my+dy*y,mz))).normalized();ok,loc,_,_,o,_=s.ray_cast(d,origin,ray,distance=cd.clip_end);pts.append([o.name if ok else None,(loc-origin).length if ok else None,ok and o.name in art])
 out.append(dict(f=f,origin=list(origin),forward=list(w.to_quaternion()@Vector((0,0,-1))),hits=pts))
(j/'geometry-evidence.json').write_text(json.dumps(out,separators=(',',':')))
for a,z in ((1,46),(47,70),(71,102),(103,134)):
 mid=a+(z-a+1)//2;hits=out[mid-1]['hits'];print('MIDPOINT',mid,len(set(x[0] for x in hits if x[2])),hits)
