"""Actual R26 → pigment-only style experiment: compare exact target native state.
No motion repair, no image rendering, no fixture/scene authorization.
"""
import bpy as b
import hashlib,json,sys
from pathlib import Path
S=b.context.scene;O=b.data.objects
mode,out,base=sys.argv[sys.argv.index('--')+1:]
out=Path(out);base=Path(base)
FRAMES=(144,197)
ROOTS=('Redhead','DAD | R6','BabySister','WindowMom','RespondingFirefighterA','RespondingFirefighterB','Commuter0','Commuter1','Commuter2','P01 unique carry-size fire engine','First claim sign','First gate sign')
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def digest(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def num(v):return round(float(v),5)
def seq(a):return [num(x)for x in a]
def mx(a):return [seq(v)for v in a]
def state():
 rows={}
 for fr in FRAMES:
  S.frame_set(fr);b.context.view_layer.update(); dg=b.context.evaluated_depsgraph_get()
  gs={}
  for name in ROOTS:
   root=O[name];mat={}
   for x in [root,*root.children_recursive]:
    e=x.evaluated_get(dg)
    r={'type':x.type,'matrix':mx(e.matrix_world),'hide_render':bool(e.hide_render),
       'material_slots':[v.material.name if v.material else None for v in e.material_slots]}
    if x.type=='ARMATURE':
     r['bones']={v.name:mx(v.matrix) for v in e.pose.bones}
    if x.type in ('MESH','FONT'):
     m=e.to_mesh()
     try:r['evaluated_geometry']=digest({'vertices':[seq(v.co)for v in m.vertices],'faces':[list(p.vertices)for p in m.polygons]})
     finally:e.to_mesh_clear()
    mat[x.name]=digest(r)
   gs[name]=mat
  cam=S.camera; c=cam.evaluated_get(dg)
  lights={}
  for l in [x for x in S.objects if x.type=='LIGHT']:
   e=l.evaluated_get(dg);lights[l.name]=digest({'matrix':mx(e.matrix_world),'hide':bool(e.hide_render),'kind':e.data.type,'energy':num(e.data.energy),'color':seq(e.data.color)})
  rows[str(fr)]={'groups':gs,'active_camera':{'name':cam.name,'matrix':mx(c.matrix_world),'lens':num(c.data.lens),'shift':[num(c.data.shift_x),num(c.data.shift_y)]},'lights':lights}
 return {'actual_frames':rows,'color_management':{'view_transform':S.view_settings.view_transform,'look':S.view_settings.look,'gamma':num(S.view_settings.gamma),'exposure':num(S.view_settings.exposure),'engine':S.render.engine},'fps':[S.render.fps,S.render.fps_base]}
def material_art():
 sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'recovery-20270101'))
 from r28_bright_cartoon_palette import LOUNGE,HALL,TIMED_HALL_ONLY,REQUIRED,ACTORS
 subjects=set(LOUNGE)|set(HALL)|set(TIMED_HALL_ONLY);ans=[]
 for oid in sorted(subjects):
  ob=O.get(oid)
  if ob is None:assert oid not in REQUIRED;continue
  m=ob.material_slots[0].material;nodes=m.node_tree.nodes
  shader=nodes['EP04 R28 softly retain shading on real room geometry']
  v=nodes['EP04 R28 camera ambient blend amount']
  assert v.inputs[0].links[0].from_node.type=='LIGHT_PATH' and v.inputs[0].links[0].from_socket.name=='Is Camera Ray'
  assert shader.inputs[0].links[0].from_node==v and shader.inputs[1].is_linked
  if oid in TIMED_HALL_ONLY:
   for fr,z in ((1,0),(171,0),(172,TIMED_HALL_ONLY[oid][2]),(220,TIMED_HALL_ONLY[oid][2]),(221,0)):
    S.frame_set(fr);assert abs(v.inputs[1].default_value-z)<1e-6
  ans.append([oid,m['EP04_R28_camera_color'],shader.inputs[1].links[0].from_node.name])
 for oid in ROOTS[:9]:
  for ob in [O[oid],*O[oid].children_recursive]:
   assert all(not x.material.get('EP04_R28_camera_color') for x in ob.material_slots if x.material)
 return ans
captured=state()
if mode=='before':
 assert not out.exists()
 out.write_text(json.dumps({'actual_baseline_native_sha256':sha(Path(b.data.filepath)),'state':captured},indent=2,allow_nan=False)+'\n')
elif mode=='after':
 prior=json.loads(base.read_text())
 if captured!=prior['state']:
  # Print differing role names only, never stock rig material bytes.
  for fr,q in captured['actual_frames'].items():
   p=prior['state']['actual_frames'][fr]
   print('STYLE_ONLY actual changed group names',fr,[x for x in q['groups'] if q['groups'][x]!=p['groups'][x]],
         'camera differs',q['active_camera']!=p['active_camera'],'lights differ',q['lights']!=p['lights'],flush=True)
  raise ValueError("Style-only pose/object geometry/camera/lighting changed from the exact pre-palette native")
 a=material_art()
 out.write_text(json.dumps({'mode':'actual R26 baseline to palette-only diagnostic','native_sha256':sha(Path(b.data.filepath)),
   'baseline_native_sha256':prior['actual_baseline_native_sha256'],'baseline_state_sha256':sha(base),
   'actual_target_ordinals':[143,196],'actual_target_state_matches_before':True,
   'actual_states':captured,'camera_ray_environment_materials':a,'scope_is_not_stage_or_motion_approval':True,
   'open_actual_motion_issue_ids':['FAM04-S01-CHILD-CAUSE-READABILITY-015','FAM04-S01-INTERCEPT-GROUND-SUPPORT-016','FAM04-S01-PRONE-GRIN-CONTINUITY-017']},indent=2,allow_nan=False)+'\n')
else:raise ValueError(mode)
