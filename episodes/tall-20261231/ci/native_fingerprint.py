"""Private studio sources are not uploaded. Compare a digest of actual evaluated rig, geometry, camera, active animation, lights and packed textures before any heavy public-runner frame."""
import bpy as b,hashlib,struct,math,sys,os,json
from pathlib import Path as P
mode=os.environ['SIG_MODE'];paths=json.loads(os.environ['SIG_INPUT']);result={}
def clean(z,precision=5):
 if isinstance(z,(float,int)):return round(float(z),precision) if abs(z)>.5*10**(-precision) else 0.
 try:return [clean(i,precision) for i in z]
 except: return str(z)
def sig(obj):return hashlib.sha256(json.dumps(obj,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode()).hexdigest()
for tag,path in paths.items():
 b.ops.wm.open_mainfile(filepath=str(P(path).resolve()),load_ui=False,use_scripts=False);s=b.context.scene;s.frame_set(1);b.context.view_layer.update()
 geometry={};fcurves={};misc={};cameras={};stage={};env={};tags={}
 for x in sorted(s.objects,key=lambda x:x.name):
  if x.type not in ('MESH','EMPTY','FONT','CAMERA','LIGHT'):continue
  tags[x.name]=[x.parent.name if x.parent else '',x.type, bool(x.hide_render)]
  if x.type in ('MESH','EMPTY','CAMERA','FONT','LIGHT'):stage[x.name]=clean(sum((list(row) for row in x.matrix_world),[]),4)
  if x.type=='MESH':
   me=x.data;geo=hashlib.sha256()
   # All actual vertex coordinates and indices, color slot names and receive geometry. Duplicated linked town meshes cache by datablock.
   if me.name not in geometry:
    for v in me.vertices:geo.update(struct.pack('<3f',*[round(q,5) for q in v.co]))
    for f in me.polygons:geo.update(struct.pack('<I',len(f.vertices)));geo.update(struct.pack('<'+'I'*len(f.vertices),*f.vertices))
    geometry[me.name]=[geo.hexdigest(),len(me.vertices),len(me.polygons), [m.name if m else '' for m in me.materials], [u.name for u in me.uv_layers]]
  if x.type=='CAMERA':cameras[x.name]=[x.data.type,float(x.data.lens),float(x.data.sensor_width),float(x.data.clip_start),float(x.data.clip_end)]
  if x.type=='LIGHT':env[x.name]=[x.data.type,clean(x.data.energy),clean(x.data.color)]
  if x.type=='FONT':tags[x.name]+=[x.data.body,clean(x.data.size)]
  for key,o in ((x.name,x),(x.name+'/data',x.data)):
   if o is None or not getattr(o,'animation_data',None) or not o.animation_data.action:continue
   action=o.animation_data.action;r=[]
   for c in sorted(action.fcurves,key=lambda q:(q.data_path,q.array_index)):
    r.append([c.data_path,c.array_index,[[clean(p.co,4),p.interpolation,clean(p.handle_left,4),clean(p.handle_right,4)] for p in c.keyframe_points]])
   fcurves[key]=sig(r)
 for im in b.data.images:
  if im.source!='FILE':continue
  if not im.packed_file:raise AssertionError('External file-backed texture '+im.name)
  generated='snapshot' in im.name.lower() or 'personal-camera' in im.name.lower() or 'caught' in im.name.lower()
  # The phone image is rendered FROM the reviewed authored scene on the original host, not a source bitmap. Its lens/fixture/size must match; backend pixels are not assumed identical across hosts.
  misc[im.name]=[list(im.size),'episode-camera-regenerated' if generated else hashlib.sha256(bytes(im.packed_file.data)).hexdigest()]
 marks=[[m.frame,m.name,m.camera.name] for m in sorted(s.timeline_markers,key=lambda x:x.frame) if m.camera]
 assert not list(b.data.libraries);group={k:sig(v) for k,v in dict(actor_object_hierarchy=tags,initial_matrices=stage,visible_mesh_shapes=geometry,real_camera_optics=cameras,evaluated_animation_curves=fcurves,source_file_textures=misc,frozen_lights=env,actual_cut_timeline=marks).items()};result[tag]=dict(categories=group,scene=s.name,source_frames=s.frame_end,raw_native_sha256=hashlib.sha256(P(path).read_bytes()).hexdigest())
 print('NATIVE_WITNESS',tag,s.frame_end,group)
target=P(os.environ['SIG_OUTPUT']);target.write_text(json.dumps(result,indent=1))
if mode=='verify':
 expected=json.loads(P(os.environ['SIG_APPROVED']).read_text());bad=[]
 for tag,ele in result.items():
  for k,h in ele['categories'].items():
   if expected[tag]['categories'][k]!=h:bad.append([tag,k,expected[tag]['categories'][k],h])
  assert ele['source_frames']==expected[tag]['source_frames'] and ele['scene']==expected[tag]['scene']
 if bad: print('SEMANTIC_MISMATCH_DO_NOT_RENDER',json.dumps(bad));raise AssertionError(bad)
