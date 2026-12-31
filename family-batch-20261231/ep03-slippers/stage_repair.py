"""Apply measured first-draft camera/cast/props fixes; only native scene data, no rendering."""
import bpy as b,math as m,sys,json,ast,hashlib
from pathlib import Path
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view as proj
from mathutils import Quaternion
S=b.context.scene;U=2.6
cwd=Path(__file__).resolve().parent
props,out=map(Path,sys.argv[sys.argv.index('--')+1:])
assert not out.exists() and S['ep03_epoch']=='replacement-v11'
def u(p):return V(p)*U
def O(n):return b.data.objects[n]
def ref(o):return o if isinstance(o,b.types.Object) else O(o)
def key(f,o,p,v):
 o=ref(o);setattr(o,p,v);o.keyframe_insert(p,frame=f)
def actor_set(o,fs,fz,x,y,angle,staging='cut'):
 o=ref(o)
 if fz<fs:raise ValueError('invalid closed interval')
 iso=o.name=='Dad canonical scale-to-scene convention'
 z=0.0 if iso else 3*o.scale.z+.014
 for fc in o.animation_data.action.fcurves:
  if fc.data_path not in ('location','rotation_euler'):continue
  for k in range(len(fc.keyframe_points)-1,-1,-1):
   kp=fc.keyframe_points[k]
   if fs<=kp.co[0]<=fz:fc.keyframe_points.remove(kp,fast=True)
  fc.update()
 for f in {fs,fz}:
  key(f,o,'location',V((x*U,y*U,z)));key(f,o,'rotation_euler',(0,0,m.radians(angle)))
 if staging=='cut':
  for fc in o.animation_data.action.fcurves:
   if fc.data_path in ('location','rotation_euler'):
    for k in fc.keyframe_points:
     if k.co[0]==fs or k.co[0]==fz:k.interpolation='CONSTANT'
for n in ('Mom','Brother'):
 for o in [O(n),*O(n).children_recursive]:
  o.hide_viewport=False
  if o.name in b.context.view_layer.objects:o.hide_set(False)
# An archived alternative must never leak onto Mom just because the archived active group was hidden.
gl=O('Mom | blue sunglasses plot variation')
for o in [gl,*gl.children_recursive]:
 o.animation_data_clear();o.hide_render=True;o.hide_viewport=True
rows=[
 ('Redhead',0,16,-.56,1.65,-25),('Redhead',17,36,-2.82,-.38,-105),('Redhead',37,61,.0,1.77,-5),
 ('Redhead',62,101,-.23,-2.89,167),('Redhead',102,133,-.36,-.42,-13),('Redhead',314,333,-.73,1.69,5),
 ('Redhead',547,579,-.19,.24,7),('Redhead',580,619,-2.0,1.10,-38),('Redhead',620,642,-.47,.22,40),
 ('Redhead',643,691,.11,.92,7),('Redhead',692,790,.06,.95,12),('Redhead',1126,1180,-.53,-.65,5),
 ('Mom',0,16,.46,1.62,170),('Mom',102,133,.22,-.45,-15),('Mom',164,190,-.22,1.65,-8),
 ('Mom',314,333,.34,1.88,-10),('Mom',334,345,11.26,.46,180),('Mom',346,363,11.10,.67,168),
 ('Mom',364,415,11.05,.69,-21),('Mom',511,546,-.55,.30,-4),('Mom',643,691,-.53,.14,-5),
 ('Mom',692,790,-.46,-.30,12),('Mom',915,938,-.22,-3.51,-5),('Mom',939,1011,-.40,.0,8),('Mom',1051,1125,-.54,.07,54),
 ('Mom',1126,1180,-.77,.10,9),('Grandma',0,16,1.42,.97,158),
 ('Grandma',191,230,1.04,1.67,-4),('Grandma',314,333,1.02,1.63,9),('Grandma',643,691,.81,.25,2),
 ('Grandma',692,790,.73,.57,-8),('Brother',231,264,.032,1.68,-4),('Brother',314,333,-.20,1.86,11),
 ('Dad canonical scale-to-scene convention',511,546,.67,.45,4),('Dad canonical scale-to-scene convention',620,642,.44,.40,-18),
 ('Dad canonical scale-to-scene convention',1012,1125,.43,.115,2),('Dad canonical scale-to-scene convention',1126,1180,.42,.24,4),
 ('stranger',62,101,-.29,-3.81,-5)
]
for args in rows:actor_set(*args)
def anim_vis(o,spans):
 if o.animation_data:
  for fc in list(o.animation_data.action.fcurves):
   if fc.data_path=='hide_render':o.animation_data.action.fcurves.remove(fc)
 for f in sorted({0,*[i for a,z in spans for i in (a,z+1) if i<=1180]}):
  key(f,o,'hide_render',not any(a<=f<=z for a,z in spans))
for n,spans in {
 'Mom':[(0,16),(102,133),(164,190),(314,415),(511,546),(643,790),(915,1011),(1051,1180)],
 'Brother':[(0,16),(231,264),(314,333),(643,691)],
 'Calendar removable date 25':[(134,163)], 'Mom first returned pink pair':[(724,790)]}.items():
 o=O(n)
 for c in [o,*o.children_recursive]:
  if not c.hide_viewport:anim_vis(c,spans)
# A second real pink slipper near the couch is an acknowledged primary visual fact.
base=O('Original distinct pink pair on closet shelf')
def clone_asset(src,name):
 o=b.data.objects.new(name,None);S.collection.objects.link(o);o.scale=src.scale
 for p in src.children:
  q=p.copy();q.name=name+'/'+p.name;S.collection.objects.link(q);q.parent=o;q.matrix_basis=p.matrix_basis.copy()
 return o
couch=clone_asset(base,'Single clue pair beneath couch edge')
couch.location=u((-2.28,.86,.018));couch.rotation_euler.z=.5
for o in [couch,*couch.children_recursive]:anim_vis(o,[(580,619)])
lic=json.loads((cwd/'asset-pins.json').read_text())
def import_gift(n,filename,span,width,actor):
 f=props/filename;pin=next(x for x in lic['props'] if x['file']==filename)
 assert hashlib.sha256(f.read_bytes()).hexdigest()==pin['sha256']
 pre=set(b.data.objects);b.ops.import_scene.gltf(filepath=str(f.resolve()));b.context.view_layer.update()
 allobj=set(b.data.objects)-pre
 meshes=[o for o in allobj if o.type=='MESH'];assert meshes
 if filename=='sandwich.glb':
  meshes=[o for o in meshes if 'right' in o.name.lower()];assert len(meshes)==1
 q=b.data.objects.new(n,None);S.collection.objects.link(q)
 s=[o.matrix_world@V(v) for o in meshes for v in o.bound_box]
 lo=V([min(p[i] for p in s) for i in range(3)]);hi=V([max(p[i] for p in s) for i in range(3)]);center=(lo+hi)/2
 for v in meshes:
  w=v.matrix_world.copy();w.translation-=center;v.parent=q;v.matrix_world=w
 for v in allobj:
  if v.type!='MESH':b.data.objects.remove(v,do_unlink=True)
 dims=hi-lo;factor=width*U/max(dims.x,dims.y)
 q.scale=(factor,)*3;q['source_sha256']=pin['sha256'];q['source_url']=pin['page']
 arm=O(actor+' Right Arm')
 for f in range(span[0],span[1]+1,2):
  S.frame_set(f);b.context.view_layer.update()
  hand=arm.matrix_world@V((.5,-.04,-1.46))
  key(f,q,'location',hand);key(f,q,'rotation_euler',(.09,.1,arm.matrix_world.to_euler().z))
 for o in [q,*q.children_recursive]:anim_vis(o,[span])
 return q
import_gift('Mint knit scarf Mom folds','scarf.glb',(164,190),.45,'Mom')
import_gift('Grandma knit socks in actual hand','socks.glb',(191,230),.32,'Grandma')
import_gift('Brother unexpected real sandwich','sandwich.glb',(231,264),.285,'Brother')
# Preserve story reasoning from the independently authored optics list; use measured actor/prop landmarks for refinements.
ast0=ast.parse((cwd/'preflight.py').read_bytes());txt=next(a for a in ast0.body if isinstance(a,ast.Assign) and any(isinstance(z,ast.Name) and z.id=='T' for z in a.targets))
T=ast.literal_eval(txt.value)
T['dad_flashback_cupboard']=['R6 | Head','Original distinct pink pair on closet shelf']
T['slipper_by_couch']=['Redhead | Head','Single clue pair beneath couch edge']
T['mom_scarf_wrap'].append('Mint knit scarf Mom folds')
T['grandma_sock_insert'].append('Grandma knit socks in actual hand')
T['brother_sandwich'].append('Brother unexpected real sandwich')
T['table_family_hook'].append('Family wrapping table top')
# Camera fixes are limited to optics. Deliberate camera elevations and lens intent remain per shot.
eye_over={
 'table_family_hook':(1.98,-2.1,2.43), 'narrator_marks_calendar':(-1.14,-1.63,1.52),
 'dad_mailbox':(-.12,-8.13,1.61), 'dad_holiday_sign':(.39,-2.61,1.77),
 'dad_and_redhead_accusation':(.08,-2.48,1.66), 'slipper_by_couch':(-.42,.18,1.50),
 'unwrapping_day_wide':(.12,-2.40,2.20), 'returns_at_same_home':(-.08,-6.33,1.64),
 'mom_wraps_dad':(.57,-2.72,1.71),'readable_dec31_tag':(.68,-2.71,1.51),
 'redhead_closes_to_camera':(-.04,-2.61,1.72),
}
preserve={'globe_outgoing','globe_returns','dec_25_reveal','calendar_days_advance','close_flags_and_slippers'}
M=sorted(S.timeline_markers,key=lambda t:t.frame)
for i,t in enumerate(M):
 if t.name in preserve:continue
 a=t.frame;z=M[i+1].frame-1 if i+1<len(M) else 1180
 f=(a+z)//2
 S.frame_set(f);b.context.view_layer.update();c=t.camera
 lens=float(c.data.lens)
 targets=[]
 for n in T[t.name]:
  o=O(n)
  if o.type=='MESH':
   bound=[o.matrix_world@V(v) for v in o.bound_box]
   if 'Head' in n:targets+=bound
   else:targets.append(sum(bound,V((0,0,0)))/8)
  else:targets.append(o.matrix_world.translation.copy())
 center=sum(targets,V((0,0,0)))/len(targets)
 eye=u(eye_over[t.name]) if t.name in eye_over else c.location.copy()
 if t.name in ('dad_holiday_sign','table_family_hook','unwrapping_day_wide','mom_wraps_dad','dad_and_redhead_accusation'):
  center.z-=.17*U
 elif t.name=='readable_dec31_tag':
  center=O('Near-front date typography').matrix_world.translation.lerp(O('R6 | Head').matrix_world.translation,.52);lens=min(lens,38)
 elif t.name in ('redhead_closes_to_camera','closing_flash_hold'):
  center.z-=.06*U
 elif t.name=='slipper_shock_hold':
  center.z-=.165*U;lens=min(lens,39)
 elif t.name=='slipper_joy_softens':
  center.z-=.024*U
 else:
  center.z-=.13*U
 c.location=eye;c.rotation_mode='QUATERNION';c.rotation_quaternion=(center-eye).to_track_quat('-Z','Y')
 b.context.view_layer.update()
 coords=[proj(S,c,p) for p in targets]
 mul=min(1,min(.410/max(.001,abs(v.x-.5),abs(v.y-.5)) for v in coords))
 c.data.lens=max(20,lens*mul)
 for g,step in ((a,0),(z,.020)):
  c.location=eye.lerp(center,step);c.rotation_quaternion=(center-c.location).to_track_quat('-Z','Y')
  c.keyframe_insert('location',frame=g);c.keyframe_insert('rotation_quaternion',frame=g)
 for fcv in c.animation_data.action.fcurves:
  for kp in fcv.keyframe_points:kp.interpolation='LINEAR'
for o in S.objects:
 if o.animation_data and o.animation_data.action:
  for fc in o.animation_data.action.fcurves:
   if fc.data_path=='hide_render':
    for p in fc.keyframe_points:p.interpolation='CONSTANT'
S.frame_set(0)
S['ep03_native_scope']='Replacement shot repairs r2; native scene only; requires independent render and contact QA'
b.context.preferences.filepaths.save_version=0;b.ops.file.pack_all();b.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True)
print('Saved native r2 only, camera corrections, archive visibility states and 3 authentic small gifts')
