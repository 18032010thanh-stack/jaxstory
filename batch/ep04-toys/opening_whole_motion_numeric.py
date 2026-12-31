"""Read literally the native motion state on all output 0..219 and first next shot; no renders."""
import bpy as b, sys,json, math, time, collections, hashlib
from pathlib import Path
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view as PJ
S=b.context.scene; O=b.data.objects; dep=b.context.view_layer
roots={n:O[k] for n,k in {
'dad':'DAD | R6','baby':'BabySister','red':'Redhead','engine':'P01 unique carry-size fire engine','claim':'First claim sign','excuse':'First gate sign'}.items()}
parts={n:O[k] for n,k in {
'dad_face':'R6 | Head','dad_left':'Left Hand | sculpt','dad_right':'Right Hand | sculpt',
'toy_mesh':roots['engine'].name+' mesh 0','baby_face':'BabySister | Head','baby_left':'BabySister | Left Arm','baby_right':'BabySister | Right Arm',
'older_face':'Redhead | Head','claim_surface':'First claim sign lacquered placard','excuse_surface':'First gate sign lacquered placard'}.items()}
def live(e):
 u=e
 while u:
  if u.hide_render:return False
  u=u.parent
 return True
def bbox(o,c):
 q=[PJ(S,c,o.matrix_world@V(x)) for x in o.bound_box]
 r=lambda f,x:round(f(v[x] for v in q),5)
 return [r(min,0),r(max,0),r(min,1),r(max,1),r(min,2)]
def dist(A,B):return round((V(A)-V(B)).length,6)
def l(o):return [round(v,6) for v in o.matrix_world.translation]
def radius_safe(b):
 x,a,y,c,z=b
 return min(1,a)-max(0,x)>0 and min(1,c)-max(0,y)>0 and z>0
def ratio_full_in(b):
 x,a,y,c,z=b
 return min(x,y,1-a,1-c)>0 and z>0
def stats(a):
 return dict(min=round(min(a),6),max=round(max(a),6),span=round(max(a)-min(a),6)) if a else None
def minworld(o):
 e=o.to_mesh()
 try:return round(min((o.matrix_world@v.co).z for v in e.vertices),6)
 finally:o.to_mesh_clear()
frames={}
start=time.monotonic()
all_lights_have_new_safety_scope=True
for f in range(1,222):
 S.frame_set(f); dg=b.context.evaluated_depsgraph_get();c=S.camera.evaluated_get(dg)
 K={n:o.evaluated_get(dg) for n,o in roots.items()}
 P={n:o.evaluated_get(dg) for n,o in parts.items()}
 d={'source_frame':2*(f-1),'blender_frame':f,'output_ordinal':f-1,'camera':S.camera.name,'camera_world':l(c),'camera_quat':list(c.matrix_world.to_quaternion()),'lens':c.data.lens,'required_roles':{},'pose':{},'props':{}}
 for k,o in K.items():
  d['required_roles'][k]={'live':live(o),'world':l(o)}
 for k,o in P.items():
  q=bbox(o,c); d['pose'][k]={'live':live(o),'bounds':q,'any_visible_projected':radius_safe(q),'full_in_view':ratio_full_in(q),'world':l(o)}
 toy=P['toy_mesh'];tc=toy.matrix_world@(sum((V(v) for v in toy.bound_box),V())/8)
 d['props']['unique_engine']={'world_centroid':list(tc),'actual_min_world_z':minworld(toy)}
 for he in ('dad_left','dad_right','baby_left','baby_right'):
  m=P[he];pts=[m.matrix_world@V(p) for p in m.bound_box]
  d['pose'][he]['part_to_engine_distance']=dist(sum(pts,V())/len(pts),tc)
 for he in ('baby_face','older_face','dad_face'):
  h=P[he];hv=h.matrix_world.to_quaternion()@V((0,-1,0)); d['pose'][he]['face_direction']=list(hv)
 frames[f]=d
cuts=[
 ('01A arrival front',1,23,{'dad_face','toy_mesh','baby_face'},set(), {'red'}),
 ('01B toy register',24,44,{'dad_face','toy_mesh','baby_face'},set(),{'red'}),
 ('01C claim',45,91,{'dad_face','toy_mesh','older_face','claim_surface'},set(),set()),
 ('01D toddler reach then lift',92,125,{'baby_face','toy_mesh'},set(),{'red'}),
 ('01E testing excuse',126,171,{'dad_face','toy_mesh','baby_face','older_face','excuse_surface'},set(),set()),
 ('01F prone push',172,220,{'dad_face','toy_mesh','older_face'},set(),{'baby'})]
findings={}
for name,a,z,parts0,_,hidden in cuts:
 r=[frames[f] for f in range(a,z+1)];st=dict(scope=[a-1,z-1],source_range=[2*(a-1),2*(z-1)],camera_pose_path=round(sum(dist(x['camera_world'],y['camera_world']) for x,y in zip(r,r[1:])),6), projected_required_roles={})
 for part in sorted(parts0):
  d=[x['pose'][part] for x in r];st['projected_required_roles'][part]=dict(required_frames=len(d),native_render_visible=sum(q['live'] for q in d),any_in_frame_and_live=sum(q['live'] and q['any_visible_projected'] for q in d),full_bounds_in_frame_and_live=sum(q['live'] and q['full_in_view'] for q in d))
 st.update(toy_world_z=stats([x['props']['unique_engine']['actual_min_world_z'] for x in r]), actor_paths={p:round(sum(dist(x['required_roles'][p]['world'],y['required_roles'][p]['world']) for x,y in zip(r,r[1:])),6) for p in ('dad','red','baby')},toy_path=round(sum(dist(x['props']['unique_engine']['world_centroid'],y['props']['unique_engine']['world_centroid']) for x,y in zip(r,r[1:])),6),unexpected_live_hides={p:[x['output_ordinal'] for x in r if x['required_roles'][p]['live']] for p in hidden})
 findings[name]=st
print(json.dumps(findings,indent=1))
f1=frames[220];f2=frames[221]
F=findings['01F prone push'];E=findings['01E testing excuse'];D=findings['01D toddler reach then lift'];A=findings['01A arrival front'];C=findings['01C claim']
fail=[]
def must(q,e):
 if not q:fail.append(e)
must(f1['camera'].startswith('01F') and f1['source_frame']==438 and f2['camera'].startswith('02A') and f2['source_frame']==440,'wrong 438/440 retained-last-to-new-first sampled source cut')
must([v['scope'] for v in findings.values()]==[[0,22],[23,43],[44,90],[91,124],[125,170],[171,219]],'whole coherent source action range changed')
for name,j in findings.items():
 must(j['camera_pose_path']>.09,f'camera ran immobile or jumped instead of motivated action in {name}')
 for n,q in j['projected_required_roles'].items():
  must(q['any_in_frame_and_live']==q['required_frames'],f'missing active primary semantic role/prop {n} {name}')
 must(not any(j['unexpected_live_hides'].values()),f'previous role really on while required hidden {name}')
must(A['actor_paths']['dad']>1.6,'Dad did not actually walk from threshold')
must(C['toy_world_z']['span']<.0035 and C['toy_world_z']['max']<.065,'same toy it is for baby not knowingly resting on actual ground')
must(D['toy_world_z']['min']<.065 and D['toy_world_z']['max']>3.6,'failure to start grounded then lift same withheld toy')
must(E['toy_world_z']['min']>4.0 and E['projected_required_roles']['excuse_surface']['full_bounds_in_frame_and_live']==46,'not actually holding simultaneous high toy and clear excuse sign')
must(F['actor_paths']['dad']>3.8 and F['toy_path']>3.8 and F['actor_paths']['red']<.002,'same Dad/engine source cause actually stationary, or older slides during stationary watch')
must(F['toy_world_z']['max']-F['toy_world_z']['min']<.002,'wheels pop through/unphysically leave ground')
must(F['projected_required_roles']['toy_mesh']['full_bounds_in_frame_and_live']>=22,'camera crop before story toy was registered')
must(all(frames[i]['props']['unique_engine']['world_centroid'][1]>=frames[i+1]['props']['unique_engine']['world_centroid'][1]-1e-5 for i in range(172,220)),'toy uncalled-for backward movement in the source grounded push')
o=Path(sys.argv[sys.argv.index('--')+1]);o.write_text(json.dumps({'mode':'actual non-render all-frame native semantic bounds/custody/movement diagnostics, not visual approval','native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'seconds':round(time.monotonic()-start,3),'source_markers':findings,'source_motion_hard_failures':fail,'source_shell_cut':[f1['camera'],f1['source_frame'],f2['camera'],f2['source_frame']],'all_output_base0_through219_and_220_boundary':frames},indent=2)+'\n')
if fail:raise SystemExit(str(fail))
