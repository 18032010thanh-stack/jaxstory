"""Reopened real 432 phone stage surface/crop/light checks, all 147. These are only numerics."""
from pathlib import Path
import bpy as b,sys,json,hashlib
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view as uv

S=b.context.scene; P=Path(b.data.filepath)
out,recipe_path,target_report=map(Path,sys.argv[sys.argv.index('--')+1:])
E18=json.loads(target_report.read_text());assert E18['all_protected_pose_camera_source_prop_and_local_fill_unchanged'] and E18['actual_current_R20_native_sha256']==hashlib.file_digest(P.open('rb'),'sha256').hexdigest()
RE={r['frame']:r for r in E18['all16_actual_native_E_source_front_face_and_steering_evidence']};assert set(RE)==set(range(109,125))
R=json.loads(recipe_path.read_text()); T=S.objects['TOY | bubble coupe root']; BA=S.objects['BabySister'];H=S.objects['BabySister | Head']
L=S.objects['R17 face-linked driver insert bounce'];assert tuple(L.light_linking.receiver_collection.objects)==(H,)
assert (S.frame_start,S.frame_end,S.render.resolution_x,S.render.resolution_y,S.render.fps)==(1,147,1080,1920,30)
assert P.name=='Parking_R20_Stock1080_Source_Shapes_Witness.blend' and S.view_settings.view_transform=='Standard'
sets={'body':{'Toy blush front beam','Toy rounded pink outer threshold','Toy rounded pink outer threshold.001','Toy side molded shoulder','Toy side molded shoulder.001','Toy low pink belly chassis','Toy rear bright panel'},
 'wheels':{o.name for o in T.children_recursive if o.name.startswith('Toy actual rubber wheel')}, 'roof':{'Warm ivory molded toy canopy','Rear warm ivory pillar','Rear warm ivory pillar.001'},
 'head':{H.name},'palm':{'Plate.001','BabySister | Right Arm'},'rim':{'Toy front steering wheel circle.014','Toy front steering wheel circle.015'},
 'escortfeet':{'Redhead | Left Leg','Redhead | Right Leg','Left Leg | sculpt','Right Leg | sculpt'}}
car={o.name for o in T.children_recursive if o.type=='MESH' and o not in BA.children_recursive}
assert len(car)>30
samples={}
def pointlist(obj,d,group):
    q=obj.evaluated_get(d); W=q.matrix_world
    if group=='head':return [W@V(p) for p in ((-.13,-.5,.09),(.13,-.5,.09),(0,-.5,-.14),(-.13,-.5,-.12),(.13,-.5,-.12),(0,-.51,0),(0,-.5,.20),(0,-.5,-.04))]
    if obj.name not in samples:
      mesh=q.to_mesh()
      try: v=[p.co.copy() for p in mesh.vertices]
      finally:q.to_mesh_clear()
      ii=list(range(0,len(v),max(1,len(v)//(18 if group in ('body','palm','rim') else 12))))
      for i in range(3):ii.extend((min(range(len(v)),key=lambda j:v[j][i]),max(range(len(v)),key=lambda j:v[j][i])))
      samples[obj.name]=[v[j]for j in sorted(set(ii))]
    return [W@x for x in samples[obj.name]]
def inframe(q):
    return q.z>.03 and .02<q.x<.98 and .02<q.y<.98
rows=[]; issues=[]
for f in range(1,148):
    S.frame_set(f); b.context.view_layer.update();d=b.context.evaluated_depsgraph_get();cam=S.camera
    tag=cam.name[2]; assert tag in 'ABCDEF'
    orig=cam.matrix_world.translation; actual={}; direct=[]
    for group,names in sorted(sets.items()):
      seen={}
      for n in sorted(names):
        obj=S.objects[n]; q=obj.evaluated_get(d)
        if q.hide_render:continue
        for p in pointlist(obj,d,group):
          near=uv(S,cam,p)
          if not inframe(near):continue
          rx=p-orig;ok,at,N,_,hit,_=S.ray_cast(d,orig,rx.normalized(),distance=rx.length+.018)
          if not ok or hit.name!=obj.name:continue
          seen[n]=seen.get(n,0)+1
          if group=='head' and tag=='E':
            I=L.matrix_world.to_quaternion()@V((0,0,1)); blocked,_,_,_,o,_=S.ray_cast(d,at+N*.002,I,distance=150)
            direct.append({'lambert':N.dot(I),'occluder':o.name if blocked else None})
      actual[group]={'hits':sum(seen.values()),'surfaces':seen}
    Q=[uv(S,cam,S.objects[n].evaluated_get(d).matrix_world@V(q))for n in car if not S.objects[n].evaluated_get(d).hide_render for q in S.objects[n].bound_box]
    bounds=[min(v.x for v in Q),max(v.x for v in Q),min(v.y for v in Q),max(v.y for v in Q)]
    wid=bounds[1]-bounds[0]
    if f in range(109,125):assert abs(L.data.energy-1.60)<1e-5
    else:assert L.data.energy==0
    if tag in 'BCEF':
      if min(bounds)<=.021 or max(bounds)>=.979:issues.append([f,tag,'actual visible vehicle exterior cropped',bounds])
      if len(actual['body']['surfaces'])<3 or len(actual['wheels']['surfaces'])<2:issues.append([f,tag,'source-required visible pink exterior and distinct wheels failed'])
    if tag in 'BC' and (actual['head']['hits']<4 or wid<.23):issues.append([f,tag,'side baby/toy subordinated'])
    if tag=='E':
      verified=RE[f];v=verified['actual_camera_pose_front_angle_and_direct_surface'];front=verified['actual_linked_light_front_points'];core=verified['actual_core_face_fill']
      if v['head_front_visible_bbox_px'][0]<24 or v['head_front_visible_bbox_px'][1]<33 or v['actual_face_front_grid_visible']<14 or not all(v['actual_face_landmarks'][:3]) or sum(v['palm_true_hits'].values())<6 or len(v['rim_true_hits'])<3 or wid<.67:issues.append([f,tag,'actual front-plane eye-mouth or true steering/full exterior absent'])
      if sum(x['blocker'] is None and x['lambert']>.54 for x in front)<14 or not all(x['blocker'] is None and x['lambert']>.65 for x in core):issues.append([f,tag,'actual front-plane direct core light paths fail'])
    if tag=='F' and len(actual['escortfeet']['surfaces'])<3:issues.append([f,tag,'families cannot be seen walking with grounded feet'])
    rows.append({'n':f-1,'original_native_60_ordinal':2*(f-1),'actual_camera':cam.name,'visible_car_bound':bounds,'actual_first_hit_source_surfaces':actual,'face_fill_geometry':direct})
O={'schema':1,'actual_native_sha256':hashlib.file_digest(P.open('rb'),'sha256').hexdigest(),'all147_loaded':len(rows)==147,'rows':rows,'issues':issues,'not_visual_QA':True}
out.write_text(json.dumps(O,indent=2,ensure_ascii=False)+'\n')
print('Exact real native phone geometry all147 completed; issues',len(issues),issues[:8])
