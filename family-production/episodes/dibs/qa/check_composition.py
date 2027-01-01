"""Check true evaluated silhouette bounds, visible target surfaces and rectangular screen aspect, without rendering."""
import bpy as b, json, math, numpy as np, hashlib,sys
from pathlib import Path
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view as pr
s=b.context.scene;P=Path(b.data.filepath).parent;groups=['Mom','Brother','Redhead'];parts=['Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg'];results={}
def hit(d,eye,t):
 u=(t-eye).normalized();p=eye.copy()
 for _ in range(28):
  dst=(t-p).dot(u)+.028
  if dst<=0:return ''
  h,v,_,_,o,_=s.ray_cast(d,p,u,distance=dst)
  if not h:return ''
  if not o.evaluated_get(d).hide_render:return o.name
  p=v+.0008*u
 return ''
for k in [0,16,38,45,72,78,88,95,103,113]:
 s.frame_set(k+1);d=b.context.evaluated_depsgraph_get();eye=s.camera.matrix_world.translation;pmap={};gmap={};raymap={}
 for actor in groups+['remote']:
  allv=[]
  names=[actor+' | '+pa for pa in parts]if actor!='remote' else ['SharedRemote.BodyAndKeys']
  for n in names:
   obj=s.objects[n].evaluated_get(d);m=obj.to_mesh();pts=[obj.matrix_world@v.co for v in m.vertices];obj.to_mesh_clear();uv=np.array([tuple(pr(s,s.camera,p))for p in pts]);good=uv[uv[:,2]>.055];allv.extend(good)
   if good.size:pmap[n]=[round(float(x),5)for x in (good[:,0].min(),good[:,0].max(),good[:,1].min(),good[:,1].max())]
   if actor=='Mom':
    hits={}
    for t,xy in zip(pts,uv):
     if xy[2]<=.055 or not (0<=xy[0]<=1 and 0<=xy[1]<=1):continue
     n1=hit(d,eye,t);hits[n1]=hits.get(n1,0)+1
    raymap[n]=hits
  if not len(allv):continue
  m=np.array(allv);gmap[actor]=[round(float(x),5)for x in (m[:,0].min(),m[:,0].max(),m[:,1].min(),m[:,1].max())]
  if actor=='remote':
   mm=m[:,:2]*np.array([1080,1920]);_,v=np.linalg.eigh(np.cov(mm.T));ang=abs(np.degrees(np.arctan2(v[1,-1],v[0,-1])));gmap['remote_axis_degrees']=round(float(min(ang,180-ang)),3)
 results[k]={'active':s.camera.name,'bounds':gmap,'parts':pmap,'rays':raymap}
(P/'composition-full-mesh.json').write_text(json.dumps({'native':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'measured':results},indent=1));print(results[45]['bounds']);print(results[95]['bounds']);print(results[95]['rays'])
