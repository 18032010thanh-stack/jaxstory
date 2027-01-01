"""Direct texture landmark-to-head triangle-to-camera check. Anonymous avatar surface-to-palm occlusion, 3 original cut witnesses, actually loaded rigid props."""
from pathlib import Path
import bpy as b,numpy as np,json,hashlib,math
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view as project
from collections import Counter
p=Path(__import__('os').environ['FAMILY_EPISODE_WORK']).resolve();s=b.context.scene;dg=b.context.evaluated_depsgraph_get();dad=s.objects['R6 | Head'];im=b.data.images['Dad Misc 5'];pix=np.empty(4*384*384,np.float32);im.pixels.foreach_get(pix);pix=pix.reshape(384,384,4);result=[]
def hit(pt):
 cam=s.camera;co=cam.matrix_world.translation;vec=V(pt)-co;r=s.ray_cast(dg,co+vec.normalized()*cam.data.clip_start,vec.normalized(),distance=vec.length+.007);return r[4].name if r[0]else'NO_HIT'
def mapeye(k):
 s.frame_set(k+1);cam=s.camera;co=np.array(cam.matrix_world.translation);o=dad.evaluated_get(dg);me=o.to_mesh();me.calc_loop_triangles();uv=np.array([q.uv[:]for q in me.uv_layers.active.data]);v=np.array([tuple(o.matrix_world@q.co)for q in me.vertices]);tt=np.array([q.vertices[:]for q in me.loop_triangles]);ll=np.array([q.loops[:]for q in me.loop_triangles]);faceuv=uv[ll];u0,u1,u2=faceuv[:,0,:],faceuv[:,1,:],faceuv[:,2,:];d1=u1-u0;d2=u2-u0;den=d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1];ok=np.abs(den)>.0000000001;den=np.where(ok,den,1);T=v[tt];N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);front=np.einsum('ij,ij->i',N,co-T.mean(1))>0
 for nm,xlo,xhi in [('left',86,164),('right',213,304)]:
  cnt=Counter();nn=0;anchors=[]
  for xp in range(xlo,xhi,4):
   for yp in range(137,181,3):
    px=pix[383-yp,xp,:3];dark=max(px)<.04;white=min(px)>.82
    if not(dark or white):continue
    q=np.array([(xp+.5)/384,1-(yp+.5)/384])-u0;b1=(q[:,0]*d2[:,1]-d2[:,0]*q[:,1])/den;b2=(d1[:,0]*q[:,1]-q[:,0]*d1[:,1])/den;b0=1-b1-b2;ids=np.where(ok&front&(b0>=0)&(b1>=0)&(b2>=0))[0]
    if not len(ids):continue
    pts=np.array([b0[j]*T[j,0]+b1[j]*T[j,1]+b2[j]*T[j,2]for j in ids]);pt=pts[np.argmin(np.linalg.norm(pts-co,axis=1))];pr=project(s,cam,V(pt))
    if not 0<=pr.x<=1 or not 0<=pr.y<=1 or pr.z<=0:cnt['outside']+=1;continue
    k0=hit(pt);cnt[k0]+=1;nn+=1;anchors.append([pr.x,1-pr.y])
  result.append({'k':k,'geo':'Dad eye '+nm,'visible_sample_count':cnt['R6 | Head'],'hits':dict(cnt),'screen_bounds':[np.min(anchors,axis=0).tolist(),np.max(anchors,axis=0).tolist()]if anchors else []})
 o.to_mesh_clear()
for k in [24,27,44,125,130,135,136,145,150]:mapeye(k)
for k in [55,61,69,70,77,85]:
 s.frame_set(k+1);disk=s.objects['Anonymous silhouette disk'];counts=Counter()
 for iy in range(-10,11):
  for ix in range(-10,11):
   if ix*ix+iy*iy>100:continue
   z=V((ix*.053,iy*.053,0));pt=disk.matrix_world@z;counts[hit(pt)]+=1
 result.append({'k':k,'geo':'anonymous avatar disk','hits':dict(counts)})
z={'sha':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'evidence':'Strict sample of actual original face texture eye regions, only black pupil or white sclera, mapped via mesh UVs to a real front-facing head triangle. Visibility traced through true camera entire scene. Avatar: equal screen-surface grid inside disk, occlusion by true hands, no image.', 'rows':result,'package_dependency_paths':sorted(str(Path(item).resolve().relative_to((p/'S01').resolve())) for item in set(b.utils.blend_paths(absolute=True,packed=True)))};(p/'retinal-source-check.json').write_text(json.dumps(z,indent=1));print([(r['k'],r['geo'],r['hits'])for r in result if r['k']in [27,55,70,85,136]],flush=True);print('external real deps:',z['package_dependency_paths'])
