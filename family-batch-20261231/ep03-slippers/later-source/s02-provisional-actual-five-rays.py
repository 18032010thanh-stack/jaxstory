import bpy as b,sys,json,hashlib
from pathlib import Path
from mathutils import Vector as V
S=b.context.scene;assert [S.frame_start,S.frame_end]==[164,333];inv=Path(sys.argv[-2]);out=Path(sys.argv[-1]);A=json.loads(inv.read_text())['art'];rows=[]
for f in range(164,334):
 S.frame_set(f);b.context.view_layer.update();d=b.context.evaluated_depsgraph_get();c=S.camera;w=c.matrix_world;origin=w.translation;lf=c.data.view_frame(scene=S);mx=sum(v.x for v in lf)/4;my=sum(v.y for v in lf)/4;mz=sum(v.z for v in lf)/4;dx=(max(v.x for v in lf)-min(v.x for v in lf))*.3;dy=(max(v.y for v in lf)-min(v.y for v in lf))*.3;hits=[]
 for u,v in ((0,0),(1,1),(-1,1),(1,-1),(-1,-1)):
  direction=(w.to_quaternion()@V((mx+dx*u,my+dy*v,mz))).normalized();hit,p,n,i,o,M=S.ray_cast(d,origin,direction,distance=c.data.clip_end);hits.append({'uv':[u,v],'actual_hit':o.name if hit else None,'art':bool(hit and o.name in A),'depth':(p-origin).length if hit else None})
 rows.append({'ordinal':f,'camera':c.name,'actual_rays':hits,'unique_art':len({q['actual_hit']for q in hits if q['art']})})
shots=[]
for x in S.timeline_markers:
 f=x.frame;end=min([z.frame for z in S.timeline_markers if z.frame>f],default=334)-1;row=rows[(f+end+1)//2-164];shots.append({'range':[f,end],'camera':row['camera'],'midpoint_actual_rays':row['actual_rays'],'mid_unique_art':row['unique_art'],'all_missing_rays_total':sum(sum(q['actual_hit']is None for q in r['actual_rays'])for r in rows[f-164:end-163])})
proof={'status':'actual local nonrender camera geometry diagnostic for isolated later S02 source candidate; no source criterion or approval yet','native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'actual170':rows,'shot_midpoints':shots};out.write_text(json.dumps(proof,indent=2)+'\n');print([(r['range'],r['camera'],r['mid_unique_art'],r['all_missing_rays_total'])for r in shots],flush=True)
