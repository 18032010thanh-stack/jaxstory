import bpy as b,json,sys,hashlib,collections
from pathlib import Path
from mathutils import Vector as V
s=b.context.scene;P=Path(b.data.filepath).parent;box={};sel=[0,14,15,25,37,38,45,77,78,88,95,113]
for k in sel:
 s.frame_set(k+1);d=b.context.evaluated_depsgraph_get();c=s.camera;m=c.matrix_world;eye=m.translation;fr=c.data.view_frame(scene=s);xs=(min(v.x for v in fr),max(v.x for v in fr));ys=(min(v.y for v in fr),max(v.y for v in fr));groups=collections.Counter();miss=[]
 for iy in range(41):
  tp=(iy+.5)/41
  for ix in range(27):
   x=(ix+.5)/27;v=V((xs[0]+x*(xs[1]-xs[0]),ys[1]-tp*(ys[1]-ys[0]),fr[0].z));u=(m@v-eye).normalized();e=eye.copy();name='WORLD'
   for _ in range(35):
    h,pt,n,ind,o,mw=s.ray_cast(d,e,u,distance=c.data.clip_end-(e-eye).length)
    if not h:break
    if not o.evaluated_get(d).hide_render:name=o.name;break
    e=pt+u*.0008
   groups[name]+=1
   if name=='WORLD':
    dat={'x':round(x,4),'top_y':round(tp,4)}
    if abs(u.y)>.005:
     for y in [6.44,9.1,26,36]:
      dest=eye+((y-eye.y)/u.y)*u;dat[str(y)]=[round(z,2)for z in [dest.x,dest.z,(dest-eye).length]]
    miss.append(dat)
 box[k]={'camera':c.name,'points':27*41,'hits':groups,'misses':miss}
(P/'full-aperture.json').write_text(json.dumps({'native':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'anchors':box},separators=(',',':')));print([(k,len(v['misses']))for k,v in box.items()])
