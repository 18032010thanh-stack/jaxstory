from pathlib import Path
from collections import Counter
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view as proj
import bpy as b,sys,json,hashlib
J=Path(b.data.filepath).parent;S=b.context.scene; rows=[];sets={'Redhead':['Redhead | Head','Redhead | Left Arm','Redhead | Right Arm'],'YoungerBrother':['Brother | Head','Brother | Left Arm','Brother | Right Arm'],'Mother':['Mom | Head','Mom | Left Arm','Mom | Right Arm']}
def v(x):return [float(k) for k in x]
out={};qual={}
pfile=Path(__file__).resolve().parent/'chosen-endcap-geometry.json';gpar=json.loads(pfile.read_text())[0]['params']
def smooth(z):z=max(0.,min(1.,z));return z*z*(3-2*z)
for f in range(1,115):
 S.frame_set(f);dep=b.context.evaluated_depsgraph_get();cam=S.camera;pre={}
 R=b.data.objects['SharedRemote.BodyAndKeys'].evaluated_get(dep);anchor=b.data.objects['SharedRemote.anchor'].evaluated_get(dep)
 L=b.data.objects['Redhead Left Arm'].evaluated_get(dep);B=b.data.objects['Brother Right Arm'].evaluated_get(dep)
 blend=1-smooth((f-1-77)/9);off=.395+(gpar[0]-.395)*blend
 lp=L.matrix_world@V((-.5,0,-1.34)).lerp(V((-gpar[1],gpar[2],gpar[3])),blend);bp=B.matrix_world@V((.5,0,-1.34)).lerp(V((gpar[4],gpar[5],gpar[6])),blend)
 lr=(lp-(anchor.matrix_world.translation+V((off,0,0)))).length;br=(bp-(anchor.matrix_world.translation-V((off,0,0)))).length
 for actor,parts in sets.items():
  o=b.data.objects[parts[0]].evaluated_get(dep);center=o.matrix_world@(sum((V(c) for c in o.bound_box),V())/8);ndc=proj(S,cam,center)
  armhit=faced=0;occluded=0;hits=Counter()
  for ratex,ratez in [(-.27,.16),(.27,.16),(0,0),(-.20,-.17),(.20,-.17)]:
   # Source character texture at front (-Y); local coordinates approx facial landmarks, not eye texture segmentation.
   t=o.matrix_world@V((ratex,-.61,ratez));a=cam.matrix_world.translation;dest=t-a
   hit,pt,_,_,obj,_=S.ray_cast(dep,a,dest.normalized(),distance=dest.length+.35)
   hitname=obj.name if hit else None;hits[hitname]+=1
   if hitname==o.name:faced+=1
  pre[actor]={'head_center_ndc':v(ndc),'first_hit_to_face':dict(hits),'five_front_samples_reached_head':faced}
 # center ray from camera towards actual remote world center; occlusion not full silhouette
 t=anchor.matrix_world.translation;a=cam.matrix_world.translation;ray=t-a;hit,_,_,_,obj,_=S.ray_cast(dep,a,ray.normalized(),distance=ray.length+.12)
 row={'frame':f-1,'camera':cam.name,'head_samples':pre,'distance_from_nominal_grips':[lr,br],'remote_center_first_hit':obj.name if hit else None,'remote_center_ndc':v(proj(S,cam,t))};rows.append(row)
for actor in sets:qual[actor]={}
for a,z in [(0,14),(15,37),(38,77),(78,113)]:
 for actor in sets:
  subset=rows[a:z+1];n=len(subset);qual[actor][f'{a}:{z}']={'center_in_frame':sum(0<x['head_samples'][actor]['head_center_ndc'][0]<1 and 0<x['head_samples'][actor]['head_center_ndc'][1]<1 for x in subset),'at_least_2_face_rays_reached_head':sum(x['head_samples'][actor]['five_front_samples_reached_head']>=2 for x in subset),'frames':n}
out={'native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'face_samples':qual,'max_two_contact_error_until_release':max(max(x['distance_from_nominal_grips']) for x in rows if x['frame']<=80),'remote_ray_held':Counter(str(x['remote_center_first_hit']) for x in rows if x['frame']<=80),'rows':rows};(J/'evaluated-contact.json').write_text(json.dumps(out,indent=1));print('CHECK',qual,out['max_two_contact_error_until_release'],out['remote_ray_held'])
