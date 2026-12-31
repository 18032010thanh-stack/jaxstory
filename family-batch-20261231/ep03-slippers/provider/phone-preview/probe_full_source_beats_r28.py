"""Actual current loaded S01 render-visible mesh surfaces, source readability gate not visual PASS.
First-hit rays ignore truly render-hidden hierarchy; true face sample locations on real evaluated R6.
No rendering and no producer approval.
"""
import bpy as b,sys,json,hashlib
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view as project
S=b.context.scene;O=S.objects;out=Path(sys.argv[-1]);baseline='--diagnostic-baseline' in sys.argv
assert S.frame_start==0 and S.frame_end==163
def hidden(o,d):
 while o:
  if o.evaluated_get(d).hide_render:return True
  o=o.parent
 return False
def state(f):S.frame_set(f);b.context.view_layer.update();return b.context.evaluated_depsgraph_get()
def first_visible(cam,target,d):
 origin=cam.matrix_world.translation.copy();delta=target-origin
 if delta.length<1e-5:return None
 direction=delta.normalized();remain=delta.length+.035
 for _ in range(60):
  hit,p,n,i,o,mat=S.ray_cast(d,origin,direction,distance=remain)
  if not hit:return None
  if not hidden(o,d):return o.name
  nxt=p+direction*.0018;remain-=(nxt-origin).length;origin=nxt
  if remain<=0:return None
 return None
def meshes(root,d):
 return [o for o in [root,*root.children_recursive]if o.type=='MESH' and not hidden(o,d)]
def bbox(o,d):
 e=o.evaluated_get(d);return [e.matrix_world@V(v)for v in e.bound_box]
def projected(cam,pts):
 a=[project(S,cam,p)for p in pts]
 return [min(q.x for q in a),min(q.y for q in a),max(q.x for q in a),max(q.y for q in a)]
def source_prop(n,d,cam):
 root=O[n];ms=meshes(root,d);names={o.name for o in ms};pts=[p for o in ms for p in bbox(o,d)]
 if not pts:return {'prop':n,'render_visible_mesh_count':0,'sample_count':0,'visible_surface_rays':0,'projected_bbox':None}
 samples=[]
 for o in ms:
  e=o.evaluated_get(d);mesh=e.to_mesh()
  try:
   stride=max(1,len(mesh.polygons)//36)
   for p in list(mesh.polygons)[::stride]:samples.append(e.matrix_world@p.center)
  finally:e.to_mesh_clear()
 actual=[];visible=[]
 for p in samples:
  q=project(S,cam,p)
  if not(0<=q.x<=1 and 0<=q.y<=1 and q.z>0):continue
  first=first_visible(cam,p,d);actual.append(first)
  if first in names:visible.append(first)
 return {'prop':n,'render_visible_mesh_count':len(ms),'sample_count':len(samples),'inside_camera_sample_count':len(actual),'visible_surface_rays':len(visible),'visible_own_mesh_names':sorted(set(visible)),
         'projected_bbox':projected(cam,pts),'front_hit_names':sorted(set(x for x in actual if x))}
def source_face(n,d,cam):
 o=O[n];e=o.evaluated_get(d);me=e.to_mesh()
 try:
  vs=[e.matrix_world@q.co for q in me.vertices];faces=[tuple(p.vertices)for p in me.polygons];bt=BVHTree.FromPolygons(vs,faces)
 finally:e.to_mesh_clear()
 out=[]
 for x,z,label in ((-.23,.15,'left_eye_area'),(.23,.15,'right_eye_area'),(0,-.22,'mouth_center'),(-.16,-.17,'left_mouth_area'),(.16,-.17,'right_mouth_area'),(0,.10,'central_face')):
  origin=e.matrix_world@V((x,-1.2,z));dir=(e.matrix_world.to_quaternion()@V((0,1,0))).normalized()
  p,normal,i,dist=bt.ray_cast(origin,dir,3.)
  assert p is not None,(n,x,z,'missing actual front face surface')
  ndc=project(S,cam,p);hit=first_visible(cam,p,d)
  out.append({'label':label,'actual_face_surface_world':list(p),'ndc':list(ndc),'first_visible_hit':hit,'visible':hit==n and 0<=ndc.x<=1 and 0<=ndc.y<=1 and ndc.z>0})
 return {'head':n,'actual_selected_misc':int(o.evaluated_get(d).get('current_misc_id',o.get('current_misc_id'))),'samples':out,'actual_face_visible_count':sum(q['visible']for q in out)}
def head_centers(roles,d,cam):
 out=[]
 for n in roles:
  o=O[n+' | Head'];pts=bbox(o,d);p=sum(pts,V((0,0,0)))/8;hit=first_visible(cam,p,d);q=project(S,cam,p)
  names={x.name for x in meshes(O[n],d)}
  out.append({'role':n,'actual_head_ndc':list(q),'actual_first_hit_own_role':hit in names,'first_visible_hit':hit})
 return out
def exterior_depth_rays(cam,d):
 frame=cam.data.view_frame(scene=S);low=min(v.x for v in frame),min(v.y for v in frame);high=max(v.x for v in frame),max(v.y for v in frame)
 hits={}
 for ix in range(19):
  for iy in range(15):
   x=(ix+.5)/19;y=(iy+.5)/15
   p=cam.matrix_world@V((low[0]+x*(high[0]-low[0]),low[1]+y*(high[1]-low[1]),frame[0].z))
   far=cam.matrix_world.translation+(p-cam.matrix_world.translation).normalized()*60.
   hit=first_visible(cam,far,d)
   if hit and hit.startswith('Rear window'):hits[hit]=hits.get(hit,0)+1
 return {'actual_visible_selfbuilt_exterior_first_hit_counts':hits,'total_rays':19*15,'actual_exterior_hit_count':sum(hits.values())}

# Additional source gap beats previously not in direct optical gate17..36 /102..133.
# This is read-only source completeness diagnostic, never an actual motion/visual approval.
rows=[];issues=[]
def actual_mesh_tree(o,d):
 e=o.evaluated_get(d);m=e.to_mesh()
 try:return BVHTree.FromPolygons([e.matrix_world@v.co for v in m.vertices],[tuple(p.vertices)for p in m.polygons])
 finally:e.to_mesh_clear()
for f in range(17,37):
 d=state(f);cam=S.camera;assert cam.name=='Camera narrator_marks_calendar'
 actor=head_centers(('Redhead',),d,cam)[0];paper=source_prop('Calendar actual hinged day-count paper leaf',d,cam);arm=source_prop('Redhead | Right Arm',d,cam)
 wrist=O['Redhead Right Arm'].matrix_world@V((.5,0,-1.437));tree=actual_mesh_tree(O['Calendar actual hinged day-count paper leaf'],d);near=tree.find_nearest(wrist);gap=near[3]if near and near[0] is not None else None
 if not actor['actual_first_hit_own_role'] or not paper['visible_surface_rays'] or not arm['visible_surface_rays']:issues.append([f,'source actual calendar role/paper/reach visible gap',actor['actual_first_hit_own_role'],paper['visible_surface_rays'],arm['visible_surface_rays']])
 rows.append({'ordinal':f,'source_beat':'calendar reach/repetition','actual_role':actor,'actual_calendar_paper':paper,'actual_arm':arm,'actual_wrist_to_calendar_paper_surface_world':gap})
for f in range(102,134):
 d=state(f);cam=S.camera;assert cam.name=='Camera redhead_carries_wrapped_blue';gift=source_prop('Blue exchange recipient gift',d,cam);roles=head_centers(('Redhead','Mom'),d,cam);face=source_face('Redhead | Head',d,cam)
 if gift['visible_surface_rays']<4:issues.append([f,'actual received gift surface too obscured',gift['visible_surface_rays']])
 if 126<=f and (face['actual_selected_misc']!=102 or face['actual_face_visible_count']<3 or not any(q['visible']for q in face['samples'][2:5])):issues.append([f,'actual source surprise after Mom takes gift face visibility/intent',face['actual_selected_misc'],face['actual_face_visible_count']])
 if not all(q['actual_first_hit_own_role'] for q in roles):issues.append([f,'actual source Redhead/Mom role heads obscured',roles])
 rows.append({'ordinal':f,'source_beat':'received gift→Mom takes→reaction','actually_visible_blue_gift':gift,'actual_role_centers':roles,'actual_receiver_face':face})
proof={'status':'source whole opening causal beat extra direct actual current local visibility geometry only; no pixels or motion grade. If defects, HOLD future motion scope not change approved shade candidate.', 'native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'actual_omitted_beat_visibility_observations':rows,'issues':issues};out.write_text(json.dumps(proof,indent=2)+'\n');print('Extra source two causal intervals actual52 observations',len(issues),'potential issues',issues[:12],flush=True)
