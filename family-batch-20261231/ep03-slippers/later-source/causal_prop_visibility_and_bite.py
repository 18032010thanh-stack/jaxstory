"""Later only: visible genuine mesh children / independent cloned-prop visibility and actual source sandwich bite.
No source footage, renderer, new faces/rig or earlier shot changes.
"""
import bpy as b,sys,json,hashlib,math,numpy as np
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view as project
S=b.context.scene;O=S.objects;out=Path(sys.argv[-1]);assert S.frame_end==1180 and not out.exists()
def state(f):S.frame_set(f);b.context.view_layer.update();return b.context.evaluated_depsgraph_get()
def key(o,f,p,val):setattr(o,p,val);o.keyframe_insert(p,frame=f)
def independent_visibility(o,first,last):
 if o.animation_data and o.animation_data.action:
  # Each clone's visibility has its own action. Copy before removal to prevent cross-prop mutation.
  act=o.animation_data.action
  if act.users>1:o.animation_data.action=act.copy()
  act=o.animation_data.action
  for fc in list(act.fcurves):
   if fc.data_path=='hide_render':act.fcurves.remove(fc)
 for f,x in ((0,True),(first-1,True),(first,False),(last,False),(last+1,True)):
  if 0<=f<=1180:key(o,f,'hide_render',x)
 for fc in o.animation_data.action.fcurves:
  if fc.data_path=='hide_render':
   for k in fc.keyframe_points:k.interpolation='CONSTANT'
def visible(o,d):
 while o:
  if o.evaluated_get(d).hide_render:return False
  o=o.parent
 return True
def ensure_unique_actions(roots):
 acts={}
 for root in roots:
  for o in (root,*root.children_recursive):
   act=o.animation_data.action if o.animation_data else None
   assert act is not None
   assert act.name not in acts,('shared actual visibility action',o.name,acts.get(act.name))
   acts[act.name]=o.name
 return acts
def points(o,d):
 e=o.evaluated_get(d);me=e.to_mesh()
 try:return [e.matrix_world@v.co for v in me.vertices],[tuple(p.vertices)for p in me.polygons]
 finally:e.to_mesh_clear()
def tree(o,d):
 vs,fs=points(o,d);return BVHTree.FromPolygons(vs,fs),vs
props={'Original distinct pink pair on closet shelf':(416,445),'Single clue pair beneath couch edge':(580,619),'Mom first returned pink pair':(724,790)}
props.update({f'Returned floor slippers {i:02d}':(939,1011)for i in range(18)})
original_root=O['Original distinct pink pair on closet shelf']
for n,(a,z) in props.items():
 r=O[n];r['source_sha256']=original_root['CC0 SHA256'];r['source_url']=original_root['source'];meshes=[q for q in r.children_recursive if q.type=='MESH'];assert meshes
 for o in (r,*r.children_recursive):
  o['source_sha256']=original_root['CC0 SHA256'];o['source_url']=original_root['source'];independent_visibility(o,a,z)
actions=ensure_unique_actions([O[n]for n in props])
# The same authentic independent half sandwich mesh already selected from licensed original 'right' half.
arm=O['Brother Right Arm'];handmesh=O['Brother | Right Arm'];head=O['Brother | Head'];prop=O['Brother unexpected real sandwich']
mesh=[o for o in prop.children_recursive if o.type=='MESH'];assert len(mesh)==1 and 'right'in mesh[0].name.lower()
sand=mesh[0];wrist=V((.5,0,-1.437));before={}
for f in range(231,248):
 d=state(f);before[f]={'palm':arm.matrix_world@wrist,'sandwich':prop.location.copy(),'rot':arm.rotation_euler.copy()}
def mouth_world():
 # Existing canonical R6 exact head front is local -Y and genuine selected face UV retained.
 return head.matrix_world@V((0,-.598,-.25))
def aim(t,f):
 v=arm.parent.matrix_world.inverted()@t-arm.location
 key(arm,f,'rotation_euler',wrist.rotation_difference(v).to_euler('XYZ',arm.rotation_euler))
 b.context.view_layer.update();return arm.matrix_world@wrist
def near_mouth_goal(mouth):
 # True camera→mouth ray versus genuine fixed shoulder/palm-distance sphere.
 # Near intersection is in front of mouth, not through the head, so prop can obscure face mouth naturally.
 center=arm.matrix_world.translation;origin=S.camera.matrix_world.translation;ray=(mouth-origin).normalized();L=(arm.matrix_world@wrist-center).length
 w=origin-center;bb=w.dot(ray);cc=w.length_squared-L*L;disc=bb*bb-cc
 if disc>=0:
  t=[-bb-math.sqrt(disc),-bb+math.sqrt(disc)];goal=[origin+ray*q for q in t if q>0]
  options=[p for p in goal if (p-origin).length<=(mouth-origin).length+.002]
  if options:return min(options,key=lambda p:(p-mouth).length)
 return center+(mouth-center).normalized()*L
# Keep exact source frame231–241 actual bite/mouth silhouette, lower before the physical wrap.
for f in range(231,248):
 d=state(f);mouth=mouth_world();aim_position=near_mouth_goal(mouth)
 q=0. if f<=241 else (f-241)/7.;q=q*q*(3-2*q)
 # Original fixed rigid arm cannot center its entire volume in the mouth. Actual probed
 # source-compatible wrist near sandwich side and in front of head, preserving real grip surface.
 c=S.camera.matrix_world.to_quaternion()
 offset=c@V((.35,-.12,.18)) # camera right/up/+Z; probe forward -0.18
 target=(aim_position+offset).lerp(before[f]['palm'],q);palm=aim(target,f)
 key(prop,f,'location',aim_position.lerp(before[f]['sandwich'],q))
# Before/after boundary original later release249–264 is unchanged, physical key step not across cut.
for o,path in [(arm,'rotation_euler'),(prop,'location')]:
 for fc in o.animation_data.action.fcurves:
  if fc.data_path==path:
   for k in fc.keyframe_points:
    if 231<=k.co.x<=247:k.interpolation='LINEAR'
issues=[];bite=[];pinks=[]
for f in range(231,265):
 d=state(f);mouth=mouth_world();palm=arm.matrix_world@wrist
 st,vs=tree(sand,d)
 q=project(S,S.camera,mouth);corners=[project(S,S.camera,x)for x in vs]
 ndc=[min(x.x for x in corners),min(x.y for x in corners),max(x.x for x in corners),max(x.y for x in corners)]
 nn=st.find_nearest(mouth);gap=nn[3]if nn[0] is not None else None
 a,ap=tree(handmesh,d);h,hp=tree(head,d)
 head_overlap=len(a.overlap(h))
 table=[]
 for o in S.objects:
  if o.type!='MESH' or not visible(o,d)or not o.name.startswith(('Family wrapping table top','Family wrapping table leg')):continue
  tt,_=tree(o,d);hits=a.overlap(tt)
  if hits:table.append([o.name,len(hits)])
 row={'ordinal':f,'actual_mouth_ndc':tuple(q),'actual_sandwich_bbox_ndc':ndc,'mouth_to_actual_sandwich_surface_world':gap,'hand_prop_center_gap_world':(palm-prop.matrix_world.translation).length,'actual_palm_to_sandwich_surface_world':st.find_nearest(palm)[3],'actual_source_hand_sandwich_overlap_triangles':len(a.overlap(st)),'hand_head_overlap_triangles':head_overlap,'arm_table_overlap':table}
 if 231<=f<=241:
  # Source genuine sandwich overlaps mouth silhouette. Slight original source prop contact allowed,
  # but the entire real arm must not pass through face or table.
  if not (ndc[0]-.024<=q.x<=ndc[2]+.024 and ndc[1]-.024<=q.y<=ndc[3]+.024):issues.append([f,'half sandwich not covering mouth target'])
  if gap is None or gap>.35:issues.append([f,'half sandwich too far from source bite mouth',gap])
 if f<=247 and row['actual_palm_to_sandwich_surface_world']>.15:issues.append([f,'source real sandwich grip edge detached',row['actual_palm_to_sandwich_surface_world']])
 if 248<=f<=256 and row['hand_prop_center_gap_world']>.015:issues.append([f,'authentic half sandwich exact later wrap center pivot detached'])
 if head_overlap:issues.append([f,'arm penetrates head',head_overlap])
 if table:issues.append([f,'arm penetrates actual table',table])
 bite.append(row)
# Exact vertex projection in an array using actual camera evaluated world matrix and view frame.
# Verify representative exact vertices against Blender's world_to_camera_view each observation.
def projected_inside(vs):
 cam=S.camera;inv=cam.matrix_world.normalized().inverted()
 m=np.array(inv,dtype=np.float64);v=np.array([tuple(q)for q in vs],dtype=np.float64)
 xyz=v@m[:3,:3].T+m[:3,3];depth=-xyz[:,2]
 frame=cam.data.view_frame(scene=S)
 if cam.data.type=='ORTHO':
  screen=xyz[:,:2];ref=np.array([tuple(q) for q in frame],dtype=np.float64)[:,:2]
 else:
  with np.errstate(divide='ignore',invalid='ignore'):screen=xyz[:,:2]/depth[:,None]
  ref=np.array([(q.x/-q.z,q.y/-q.z)for q in frame],dtype=np.float64)
 low=ref.min(axis=0);high=ref.max(axis=0);ndc=(screen-low)/(high-low)
 for i in (0,len(vs)//2,len(vs)-1):
  q=project(S,cam,vs[i]);assert max(abs(ndc[i,0]-q.x),abs(ndc[i,1]-q.y),abs(depth[i]-q.z))<3e-5
 return int(np.sum((depth>0)&(ndc[:,0]>=0)&(ndc[:,0]<=1)&(ndc[:,1]>=0)&(ndc[:,1]<=1)))
# Real evaluated render-visible mesh children, not empty root presence.
for f in range(334,1012):
 d=state(f)
 for n,(a,z)in props.items():
  r=O[n];mesh_objs=[q for q in r.children_recursive if q.type=='MESH']
  present=[q for q in mesh_objs if visible(q,d)]
  expected=a<=f<=z
  if bool(present)!=expected or expected and len(present)!=len(mesh_objs):issues.append([f,n,'render-visible actual mesh children differ',expected,len(present)])
  if expected:
   vs=[p for mesh_obj in present for p in points(mesh_obj,d)[0]]
   inside=projected_inside(vs)
   row={'ordinal':f,'prop':n,'actual_visible_mesh_count':len(present),'actual_vertex_count':len(vs),'actual_inside_view_vertices':inside}
   pinks.append(row)
   if n in ('Original distinct pink pair on closet shelf','Single clue pair beneath couch edge','Mom first returned pink pair') and f in (430,600,732,739) and not inside:issues.append([f,n,'source causal prop all mesh vertices offscreen'])
# Source world-return pile requires actual multiple projected licensed slippers, not only flag poles.
for f in range(939,1012):
 rows=[r for r in pinks if r['ordinal']==f and r['prop'].startswith('Returned floor slippers ')]
 count=sum(r['actual_inside_view_vertices']>0 for r in rows)
 if count<6:issues.append([f,'source worldwide pile actual visible slipper count',count])
proof={'method':'exact current actual evaluated native independent prop actions, real render-visible mesh children, selected primary source projection and halfway sandwich mouth/hand BVH; no image proof or independent approval',
       'prior_native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'actual_unique_visibility_action_count':len(actions),'source_prop_intervals':props,'actual_slipper_visible_observations':pinks,'actual_bite_observations':bite,'issues':issues}
out.with_suffix('.causal-props.json').write_text(json.dumps(proof,indent=2)+'\n')
print('Actual later causal props and bite',len(pinks),'slipper observations',len(bite),'bite frames; issues',len(issues),issues[:15],flush=True)
assert not issues
S.frame_set(0);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True,relative_remap=False)
