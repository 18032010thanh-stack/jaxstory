"""Source later camera only: both held slippers and actual returned pile remain visible.
Uses existing canonical pose, support, meshes and source floor. Actual geometry/surface projections;
no renderer, no claimed visual acceptance. Output stage in unopened private work only.
"""
import bpy as b,sys,json,hashlib,numpy as np
from pathlib import Path
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view as view
S=b.context.scene;O=S.objects;out=Path(sys.argv[-1]);assert S.frame_end==1180 and not out.exists()
def st(f):S.frame_set(f);b.context.view_layer.update();return b.context.evaluated_depsgraph_get()
def visible(o,d):
 while o:
  if o.evaluated_get(d).hide_render:return False
  o=o.parent
 return True
def pts(os,d):
 vv=[]
 for o in os:
  if o.type!='MESH' or not visible(o,d):continue
  e=o.evaluated_get(d);m=e.to_mesh()
  try:vv.extend(e.matrix_world@v.co for v in m.vertices)
  finally:e.to_mesh_clear()
 return vv
def bound(vv):
 assert vv; c=S.camera;inv=np.array(c.matrix_world.normalized().inverted(),dtype=np.float64);v=np.array([tuple(q)for q in vv],dtype=np.float64)
 xyz=v@inv[:3,:3].T+inv[:3,3];depth=-xyz[:,2];frame=c.data.view_frame(scene=S)
 fr=np.array([(q.x/-q.z,q.y/-q.z)for q in frame],dtype=np.float64);lo=fr.min(axis=0);hi=fr.max(axis=0);xy=(xyz[:,:2]/depth[:,None]-lo)/(hi-lo)
 for i in (0,len(vv)//2,len(vv)-1):
  q=view(S,c,vv[i]);assert max(abs(q.x-xy[i,0]),abs(q.y-xy[i,1]),abs(q.z-depth[i]))<3e-5
 return [float(q)for q in (*xy.min(axis=0),*xy.max(axis=0))],int(np.sum((xy[:,0]>=0)&(xy[:,0]<=1)&(xy[:,1]>=0)&(xy[:,1]<=1)&(depth>0)))
def ray(ndc,d):
 c=S.camera;fr=c.data.view_frame(scene=S);r=[(v.x/-v.z,v.y/-v.z)for v in fr]
 m=[min(q[k]for q in r)for k in (0,1)];z=[max(q[k]for q in r)for k in (0,1)]
 origin=c.matrix_world.translation;direc=(c.matrix_world.to_3x3()@V((m[0]+(z[0]-m[0])*ndc[0],m[1]+(z[1]-m[1])*ndc[1],-1))).normalized();remain=40.
 for _ in range(50):
  hit,p,n,i,obj,M=S.ray_cast(d,origin,direc,distance=remain)
  if not hit:return None
  if visible(obj,d):return obj.name
  q=p+direc*.0008;remain-=(q-origin).length;origin=q
  if remain<=0:return None
 return None
def screen_hits(bbox,names,d,n=7):
 a,c,z,t=bbox;r=[]
 for i in range(n):
  for j in range(n):
   xy=[a+(z-a)*(i+.5)/n,c+(t-c)*(j+.5)/n]
   if not all(0<=v<=1 for v in xy):continue
   hit=ray(xy,d)
   if hit in names:r.append(hit)
 return len(r)
cam=O['Camera mom_by_slipper_pile'];cam.rotation_mode='QUATERNION';cam.data.lens=29.5
cam.animation_data_clear()
P,T=V((2.30,.40,6.25)),V((-5.,3.85,2.18))
for f,k in ((939,0.),(973,.020)):
 q=P.lerp(T,k);cam.location=q;cam.rotation_quaternion=(T-q).to_track_quat('-Z','Y');cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_quaternion',frame=f)
for fc in cam.animation_data.action.fcurves:
 for k in fc.keyframe_points:k.interpolation='LINEAR'
roles={'head':[O['Mom | Head']], 'left':O['Mom seated left hand original slipper'].children_recursive,'right':O['Mom seated right hand original slipper'].children_recursive,'body':O['Mom'].children_recursive}
roots=[O[f'Returned floor slippers {i:02d}']for i in range(18)]
flags=[O['World gift note '+n]for n in ('FRA','DEU','ITA','HUN','NLD','BEL')]
rows=[];issues=[]
for f in range(939,974):
 d=st(f);info={}
 assert S.camera==cam and S.camera.data.lens==29.5
 for n,os in roles.items():
  q=pts(os,d);bb,inside=bound(q);hits=screen_hits(bb,{o.name for o in os if o.type=='MESH'},d,7)if n!='body'else None
  if min(bb[:2])<.015 or max(bb[2:])>.985 or n!='body'and not hits:issues.append([f,n,'source actor/held prop actual visible surface insufficient',bb,hits])
  info[n]={'actual_bbox_ndc':bb,'actual_vertices_in_view':inside,'surface_grid_first_hits':hits}
 all_pile=pts([o for r in roots for o in r.children_recursive],d);pbox,pcount=bound(all_pile)
 all_flags=pts([o for r in flags for o in r.children_recursive],d);fbox,fcount=bound(all_flags)
 seen=[]
 for r in roots:
  v=pts(r.children_recursive,d);bb,inc=bound(v);hits=screen_hits(bb,{o.name for o in r.children_recursive if o.type=='MESH'},d,4)
  if hits:seen.append([r.name,hits])
 if len(seen)<8 or min(pbox[:2])<.005 or max(pbox[2:])>.995:issues.append([f,'source actual pile insufficient',len(seen),pbox])
 rows.append({'ordinal':f,'actor':info,'actual_pile_bbox_ndc':pbox,'actual_pile_vertex_count_in_view':pcount,'actual_flags_bbox_ndc':fbox,'actual_flags_vertex_count_in_view':fcount,'actual_distinct_slippers_first_hit':seen})
proof={'status':'source later camera actual reopened geometry and true first-hit visibility; no image/approval','prior_native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'range':[939,973],'observations':rows,'issues':issues}
out.with_suffix('.pile-camera.json').write_text(json.dumps(proof,indent=2)+'\n');print('Actual Mom source pose and both held slippers + real pile surface first hits',len(rows),'frames issues',len(issues),issues[:5],flush=True);assert not issues
S.frame_set(0);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True,relative_remap=False)
