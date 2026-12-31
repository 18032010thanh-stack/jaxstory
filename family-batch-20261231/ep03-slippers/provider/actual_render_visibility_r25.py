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
rows=[];issues=[]
for f in [*range(17),*range(37,102),*range(134,164)]:
 d=state(f);cam=S.camera
 if f<=16:
  family=head_centers(('Redhead','Mom','Grandma'),d,cam)
  pts=[p for role in ('Redhead','Mom','Grandma')for o in meshes(O[role],d)for p in bbox(o,d)]
  box=projected(cam,pts);gift=[source_prop(n,d,cam)for n in ('Narrator red wrapped gift','Family hook table wrapped gift 0','Family hook table wrapped gift 2')]
  r={'ordinal':f,'shot':'family_hook','all_actor_bbox':box,'actor_vertical_fill':box[3]-box[1],'heads':family,'actual_wrapping_subjects':gift}
  if f in (0,8,16):r['actual_window_depth']=exterior_depth_rays(cam,d)
  if r['actor_vertical_fill']<.62:issues.append([f,'hook subjects too small',r['actor_vertical_fill']])
  if any(not h['actual_first_hit_own_role'] or not (.04<=h['actual_head_ndc'][0]<=.96 and .08<=h['actual_head_ndc'][1]<=.95)for h in family):issues.append([f,'source role heads not legible'])
  if sum(x['visible_surface_rays']>0 for x in gift)<2:issues.append([f,'source family table action lacks genuine visible gift mesh'])
 elif f<=61:
  g=source_prop('Narrator red wrapped gift',d,cam);w=source_prop('Gift wrapping-paper roll',d,cam);face=source_face('Redhead | Head',d,cam)
  bow=O['Narrator gift gold bow anchor'];front=O['Narrator gift gold ribbon front'];paper=b.data.materials['Original warming botanical wrap pattern']
  selector=paper.node_tree.nodes.get('Opening festive-original calendar isolation')
  mix=float(selector.inputs[0].default_value)if selector else None
  # Only actual genuine ribbon mesh first hits, not all hits on the larger red box.
  ribbon_names=[n for n in g.get('visible_own_mesh_names',[])if 'ribbon' in n.lower() or 'knot' in n.lower()]
  r={'ordinal':f,'shot':'wrapping','actual_red_gift':g,'actual_paper_roll':w,'actual_face':face,'actual_gold_ribbon_visible_mesh_names':ribbon_names,'actual_bow_scale':tuple(bow.scale),'actual_front_band_vertical_scale':float(front.scale.z),'authored_original_festive_pattern_selected':mix}
  if f in (37,49,61):r['actual_window_depth']=exterior_depth_rays(cam,d)
  if not g['visible_surface_rays'] or not w['visible_surface_rays']:issues.append([f,'real gift or roll actual occluded'])
  if f>=46 and (front.scale.z<.90 or min(bow.scale)<.90 or not ribbon_names):issues.append([f,'source readable major real gold bow/band absent'])
  if mix!=1.:issues.append([f,'original festive pattern not active'])
  if f==49 and w['projected_bbox'] and w['projected_bbox'][1]<-.035:issues.append([f,'source roll opening too cropped'])
 elif f<=101:
  g=source_prop('Blue exchange recipient gift',d,cam);face=source_face('Redhead | Head',d,cam);roles=head_centers(('Redhead','stranger'),d,cam)
  r={'ordinal':f,'shot':'actual_front_door_handoff','source_visible_blue_gift':g,'actual_receiver_face':face,'actual_role_centers':roles}
  if f in (62,90,101):r['actual_window_depth']=exterior_depth_rays(cam,d)
  if g['visible_surface_rays']<8:issues.append([f,'blue parcel actually occluded',g['visible_surface_rays']])
  if not g['projected_bbox'] or g['projected_bbox'][2]-g['projected_bbox'][0]<.085 or g['projected_bbox'][3]-g['projected_bbox'][1]<.055:issues.append([f,'blue real parcel too small'])
  if 85<=f<=94:
   fs=face['samples'];eyes=sum(q['visible']for q in fs[:2]);mouth=sum(q['visible']for q in fs[2:5])
   if face['actual_selected_misc']!=1 or face['actual_face_visible_count']<3 or not eyes or not mouth:issues.append([f,'receiver genuine face expression actual occlusion',face['actual_face_visible_count'],eyes,mouth])
 else:
  visible_new=[o.name for o in S.objects if o.name.startswith('Rear window')and not hidden(o,d)]
  paper=b.data.materials['Original warming botanical wrap pattern'];select=paper.node_tree.nodes.get('Opening festive-original calendar isolation')
  r={'ordinal':f,'shot':'source_calendar_isolation','actual_camera_name':cam.name,'actual_camera_matrix':[list(q)for q in cam.matrix_world],'actual_original_light_energies':{o.name:o.data.energy for o in S.objects if o.type=='LIGHT'},
     'original_roll_pattern_restored':float(select.inputs[0].default_value)if select else None,'new_window_depth_objects_render_enabled':visible_new}
  if (select and select.inputs[0].default_value!=0.) or visible_new:issues.append([f,'calendar material/added window geometry not isolated'])
 rows.append(r)
# Same-frame proof of blank-window solution; source orientation permits geometry from any rear window,
# but never accept a merely created scene object without visible actual rendered-surface rays.
for f in (0,49):
 r=next(q for q in rows if q['ordinal']==f);h=r['actual_window_depth']['actual_exterior_hit_count']
 if not h:issues.append([f,'no actual visible rear-window original geometric depth ray'])
proof={'status':'actual source optical ray/visibility diagnostic, not a pixel/visual approval','native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'source_action_ordinals':[*range(17),*range(37,102)],'observations':rows,'issues':issues,'baseline_diagnostic_only':baseline}
out.write_text(json.dumps(proof,indent=2)+'\n');print('Actual source visual surface ray preflight',len(rows),'observations issues',len(issues),issues[:12],flush=True)
if not baseline:assert not issues
