"""Room enclosure check from true Blender camera. Only numeric ray data; no pixels, images or render."""
from pathlib import Path
import bpy as b, json
from mathutils import Vector
s=b.context.scene;j=Path(b.data.filepath).parent;bad=[]
for f in range(1,135):
 s.frame_set(f);d=b.context.evaluated_depsgraph_get();c=s.camera.evaluated_get(d);w=c.matrix_world;q=w.to_quaternion();frame=c.data.view_frame(scene=s);xmin=min(v.x for v in frame);xmax=max(v.x for v in frame);ymin=min(v.y for v in frame);ymax=max(v.y for v in frame);z=frame[0].z;origin=w.translation
 for y in range(23):
  for x in range(13):
   line=(q@Vector((xmin+(xmax-xmin)*((x+.5)/13),ymin+(ymax-ymin)*((y+.5)/23),z))).normalized();ok,loc,_,_,h,_=s.ray_cast(d,origin,line,distance=c.data.clip_end)
   if not ok:bad.append((f,x,y))
(j/'interior-enclosure.json').write_text(json.dumps(dict(all_casts=134*13*23,uncovered=bad,grid=[13,23])));print('ENCLOSURE_RAYS:',134*13*23,'miss',len(bad), 'examples',bad[:14])
