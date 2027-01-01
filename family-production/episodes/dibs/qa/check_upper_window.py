import bpy as b,json
from mathutils import Vector as V
from pathlib import Path
s=b.context.scene;D=Path(b.data.filepath).parent;r={}
for k in (45,95):
 s.frame_set(k+1);d=b.context.evaluated_depsgraph_get();c=s.camera;f=c.data.view_frame(scene=s);m=c.matrix_world;eye=m.translation;xs=(min(v.x for v in f),max(v.x for v in f));ys=(min(v.y for v in f),max(v.y for v in f));ans={}
 for y in (.98,.95,.91,.86,.80,.74,.68):
  row=[]
  for x in (.05,.25,.45,.65,.85,.95):
   v=V((xs[0]+x*(xs[1]-xs[0]),ys[0]+y*(ys[1]-ys[0]),f[0].z));u=((m@v)-eye).normalized();q=eye.copy();nm='WORLD'
   for _ in range(30):
    hit,loc,_,_,o,_=s.ray_cast(d,q,u,distance=120)
    if not hit:break
    if not o.evaluated_get(d).hide_render:nm=o.name;break
    q=loc+u*.0009
   row.append(nm)
  ans[y]=row
 r[k]=ans
(D/'upper-grid-diagnostic.json').write_text(json.dumps(r,indent=1));print(r)
