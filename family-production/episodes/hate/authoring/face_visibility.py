"""Actual front-facing facial-surface triangles + targeted bicep against scene radii. No pixel approval."""
from pathlib import Path
import os,bpy as b,json,collections
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view as proj
p=Path(os.environ['FAMILY_EPISODE_WORK']).resolve()/'S01';s=b.context.scene;out=[];fs=[1,12,25,39,55,56,70,86,87,102,118,119,136,151,152,166,179,191]
for f in fs:
 s.frame_set(f);dg=b.context.evaluated_depsgraph_get();start=s.camera.matrix_world.translation
 if 56<=f<=86:continue
 for nm in ['R6 | Head','Redhead | Head'] + (['Left Arm | sculpt','Right Hand | sculpt']if f>=152 else[]):
  o=s.objects[nm].evaluated_get(dg);m=o.to_mesh();m.calc_loop_triangles();ps=[o.matrix_world@q.co for q in m.vertices];vis=[];projhead=[proj(s,s.camera,q)for q in ps];box=[(round(min(float(v[i]) for v in projhead),4),round(max(float(v[i])for v in projhead),4))for i in range(2)]
  for tri in m.loop_triangles:
   v=[ps[i]for i in tri.vertices];ctr=sum(v,V())/3;n=(v[1]-v[0]).cross(v[2]-v[0]);a=n.length*.5
   if a<1e-9:continue
   d=ctr-start;cos=n.normalized().dot(-d.normalized())
   if cos<.45:continue
   pt=proj(s,s.camera,ctr);vis.append((a*cos,ctr,0<=pt.x<=1 and 0<=pt.y<=1 and pt.z>0))
  vis.sort(key=lambda x:-x[0]);dist=collections.Counter();total=clear=within=0
  for weight,target,frustum in vis[:100]:
   total+=weight;d=target-start
   if not frustum:dist['offscreen']+=1;continue
   within+=weight;hit=s.ray_cast(dg,start,d.normalized(),distance=d.length+.002);name=hit[4].name if hit[0] else 'none';dist[name]+=1
   if name==nm:clear+=weight
  out.append({'frame':f,'object':nm,'bounds_ndc':box,'top100_frontface_weight_in_view':round(within/total,4)if total else 0,'top100_frontface_weight_own_visible':round(clear/total,4)if total else 0,'hits':dict(dist)});o.to_mesh_clear()
(p/'frustum-actual-faces.json').write_text(json.dumps(out,separators=(',',':')))
for o in out:print(o['frame'],o['object'],o['top100_frontface_weight_in_view'],o['top100_frontface_weight_own_visible'],o['bounds_ndc'])
