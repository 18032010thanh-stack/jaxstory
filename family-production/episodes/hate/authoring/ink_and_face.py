"""Read glyph mesh front-surface, occlusion by labels and source-motivated crops. No raster output."""
from pathlib import Path
import bpy as b,json,math,hashlib
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view as proj
p=Path(__import__('os').environ['FAMILY_EPISODE_WORK']).resolve();s=b.context.scene;d=b.context.evaluated_depsgraph_get();rows=[];face=[]
for k in [7,24,27,44,55,69,70,85,86,100,117,125,130,135,136,145,150,160,178,190]:
 s.frame_set(k+1);cam=s.camera;co=cam.matrix_world.translation
 for o in s.objects:
  if o.type!='MESH' or o.hide_render or not o.get('story_text'):continue
  ev=o.evaluated_get(d);me=ev.to_mesh();me.calc_loop_triangles();tris=sorted(me.loop_triangles,key=lambda t:-t.area)[:80];cnt=vis=inside=0;hitnames={};v=[ev.matrix_world@z.co for z in me.vertices]
  for tri in tris:
   pt=sum((v[j]for j in tri.vertices),V())/3;pr=proj(s,cam,pt);inc=pr.z>0 and 0<=pr.x<=1 and 0<=pr.y<=1;inside+=inc
   vec=pt-co;hit=s.ray_cast(d,co+vec.normalized()*cam.data.clip_start,vec.normalized(),distance=vec.length+.004)
   reached=bool(hit[0] and hit[4].name==o.name);vis+=reached and inc;hitnames[hit[4].name if hit[0]else'NO_HIT']=hitnames.get(hit[4].name if hit[0]else'NO_HIT',0)+1;cnt+=1
  a=[proj(s,cam,w)for w in v];rows.append({'k':k,'n':o.name,'tri':len(me.loop_triangles),'v':len(v),'inside':int(inside),'vis':int(vis),'total':cnt,'blockers':hitnames,'bounds':[min(x.x for x in a),1-max(x.y for x in a),max(x.x for x in a),1-min(x.y for x in a)]});ev.to_mesh_clear()
 # Eyes artwork must not be obscured by real curtain or UI. Only cast rays to actually forward-facing head polygons; classify tilted crop independent from self-hair.
 for nm in ['R6 | Head','Redhead | Head']:
  o=s.objects[nm].evaluated_get(d);m=o.to_mesh();m.calc_loop_triangles();v=[o.matrix_world@vv.co for vv in m.vertices];candidates=[]
  for tri in m.loop_triangles:
   pt=sum((v[j]for j in tri.vertices),V())/3;dv=pt-co;norm=(o.matrix_world.to_3x3().inverted().transposed()@tri.normal).normalized();u=norm.dot(-dv.normalized())
   if u>.40:candidates.append((u*tri.area,pt))
  hits={};inside=0
  for _,pt in sorted(candidates,key=lambda a:-a[0])[:80]:
   pr=proj(s,cam,pt)
   if pr.z<=0 or not 0<=pr.x<=1 or not 0<=pr.y<=1:continue
   inside+=1;dv=pt-co;hit=s.ray_cast(d,co+dv.normalized()*cam.data.clip_start,dv.normalized(),distance=dv.length+.005);key=hit[4].name if hit[0]else'NO_HIT';hits[key]=hits.get(key,0)+1
  face.append({'k':k,'n':nm,'in':inside,'hits':hits});o.to_mesh_clear()
result={'native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'rows':rows,'faces':face,'scope':'Loaded visibility/crops only, not perceived quality or actual public release.'};(p/'type-and-faces.json').write_text(json.dumps(result,ensure_ascii=False,indent=1));print('real checks',len(rows),len(face),'some failed',[(r['k'],r['n'],r['inside'],r['vis'],r['total'])for r in rows if r['vis']<r['total']][:36]);print('sample B face',[(z['k'],z['n'],z['hits'])for z in face if z['k']in (27,70,100,136,190)and z['n']=='R6 | Head'])
