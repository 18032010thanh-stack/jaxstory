import bpy as b,sys,json,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
from collections import Counter,defaultdict
s=b.context.scene;c=s.camera;d=b.context.evaluated_depsgraph_get();D=Path(sys.argv[sys.argv.index('--')+1]);W=90;H=160;rows={}
for f in [24,54,78,120]:
 s.frame_set(f);P=c.matrix_world.translation;Q=c.matrix_world.to_quaternion();bb=c.data.view_frame(scene=s);xl,xr=min(v.x for v in bb),max(v.x for v in bb);yb,yt=min(v.y for v in bb),max(v.y for v in bb);v=[];fs=[];tags=[]
 for raw in s.objects:
  if raw.type!='MESH' or raw.hide_render or not raw.visible_camera:continue
  z=raw.evaluated_get(d);me=z.to_mesh();me.calc_loop_triangles();a=len(v);v.extend(z.matrix_world@q.co for q in me.vertices);fs.extend(tuple(a+i for i in v.vertices) for v in me.loop_triangles)
  mats=[sl.material.name if sl.material else '--' for sl in z.material_slots];tags.extend((raw.name,mats[tr.material_index] if tr.material_index<len(mats) else '_') for tr in me.loop_triangles);z.to_mesh_clear()
 tr=BVHTree.FromPolygons(v,fs,all_triangles=True);segments=defaultdict(list);maprows=[[]for _ in range(H)];photo=Counter()
 for y in range(H):
  for x in range(W):
   vec=(Q@Vector((xl+(xr-xl)*(x+.5)/W,yt+(yb-yt)*(y+.5)/H,bb[0].z))).normalized();pt,n,idx,dist=tr.ray_cast(P,vec,c.data.clip_end);nm,m=tags[idx] if idx!=None else ('empty','empty')
   group='other'
   if nm.startswith('honey dining tabletop'):group='tabletop'
   if nm.startswith('table apron foot'):group='leg'
   if 'kitchen wood floor'==nm or 'kitchen extended subfloor'==nm:group='floor'
   if nm.startswith('family breakfast bowl') or nm.startswith('soup surface'):group='food'
   if nm.startswith('cream felt sole'):group='sole'
   if nm.startswith('pink felt upper'):group='upper'
   if nm=='Mom | Head':group='face'
   if nm.startswith('germ '):group='germ'
   if f==78 and .2<x/W<.8 and y/H>.81:photo[nm]+=1
   segments[group].append((x,y));maprows[y].append(group)
 cut={'hits':{k:{'count':len(v),'uv':[round(min(a for a,b in v)/W,3),round(min(b for a,b in v)/H,3),round((max(a for a,b in v)+1)/W,3),round((max(b for a,b in v)+1)/H,3)]}for k,v in segments.items()},'bottom_sources':photo.most_common(5)}
 if f==78:
  cut['tabletop_widths']={str(y/H):[next((i/W for i,n in enumerate(maprows[y]) if n=='tabletop'),None),next(((W-i)/W for i,n in enumerate(reversed(maprows[y])) if n=='tabletop'),None)] for y in [87,91,96,104,115,118,121,129,136]}
 rows[f]=cut
D.write_text(json.dumps(rows,indent=1))
