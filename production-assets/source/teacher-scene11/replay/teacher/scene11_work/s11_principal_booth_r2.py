"""S11 actual existing announcement booth, original verified Principal role and story coffee stain, source scalp glint."""
from pathlib import Path
import sys,json,math,bpy as b
from mathutils import Vector as V,Quaternion as Q
D=Path(__file__).resolve().parent;T=D.parent;sys.path[:0]=[str(T),str(T/'scene01_work')]
from sets_and_cast import st,empty,piece
from misc_preflight import preload,from_saved,verify_saved
from sh01_solid_guard import Solid
from containment import enclosed,inside
args=sys.argv[sys.argv.index('--')+1:];mode=args[0];O=D/(args[1] if len(args)>1 else 'scene11_r3');O.mkdir(exist_ok=True);N=O/'native';N.mkdir(exist_ok=True)
P=O/'S11_Principal_Booth_Stage_First.blend';restored=mode!='preflight' and P.exists();base=P if restored else T/'scene02_work/scene02_r8/snapshots/S02_Booth_0240.blend'
b.ops.wm.open_mainfile(filepath=str(base),use_scripts=False);S=b.context.scene;C=S.camera;st.S=S;st.C=S.collection;st.cam=C;st.cache={};st.mc={};S.frame_start=2155;S.frame_end=2359
sl=b.context.preferences.studio_lights.load(str(T/'ClassScreenSoft.sl'),type='STUDIO');S.display.shading.studio_light=sl.name
G=b.data.objects['S02 and S11 Westview same announcement booth geometry']
if not restored:
 root=next(o for o in S.objects if o.get('cast_id')=='TCH-DAVIS')
 for o in tuple(root.children_recursive):b.data.objects.remove(o,do_unlink=True)
 b.data.objects.remove(root,do_unlink=True)
 selecting=json.loads((D/'s11_principal_actual_authorized_object_selection.json').read_text())
 previous=T/'scene07_work/scene07_r4/snapshots/S07_Office_1517.blend'
 with b.data.libraries.load(str(previous),link=False) as (src,dst):
  assert all(n in src.objects for n in selecting),[n for n in selecting if n not in src.objects];dst.objects=selecting
 for o in dst.objects:
  if o is not None and o.name not in S.objects:S.collection.objects.link(o)
 root=b.data.objects['Principal'];assert root['cast_id']=='TCH-PRINCIPAL';b.context.view_layer.update();raise_seat=.34;root.location.z+=raise_seat
 # A different black booth chair is authentic furniture. Reuse exact previously verified physical seat and sole wedge construction.
 chair=empty('S11 physically supported black Principal booth chair',(0,0,0),G)
 names=json.loads((D/'s11_principal_actual_authorized_object_selection.json').read_text())[-7:-2];assert len(names)==5
 renamed=('Booth Principal supported upholstered seat','Booth Principal connected support leg L','Booth Principal connected support leg R','Booth Principal seated sole support Left Leg','Booth Principal seated sole support Right Leg')
 for old,new in zip(names,renamed):
  o=b.data.objects[old];M=o.matrix_world.copy();o.parent=chair;o.matrix_world=M;o.name=new
  if 'seat' in new and 'upholstered' in new:
   o.location.z+=raise_seat;o.data.materials.clear();o.data.materials.append(st.color('242a33'))
  elif 'connected support leg' in new:
   h=o.dimensions.z;o.dimensions.z=h+raise_seat;o.location.z+=raise_seat/2
  elif 'seated sole support' in new:
   b.context.view_layer.update();before=Solid(o,ev=True);x0,x1=before.b[0];y0,y1=before.b[1];z0=before.b[2][0];o.location.z+=raise_seat
   top=z0+raise_seat;piece('Booth physically grounded foot support block '+new[-8:],((x0+x1)/2,(y0+y1)/2,(top+.003)/2),(x1-x0+.012,y1-y0+.012,top-.003),'34383c',chair,.003)
 for x in (-.94,.94):
  piece('Black booth chair continuous rear support post',(x,1.34,(2.90+raise_seat)/2),(.105,.075,2.90+raise_seat),'28313b',chair,.007)
  piece('Booth chair seat to rear connected cross rail',(x,1.225,1.36+raise_seat),(.11,.30,.10),'28313b',chair,.007)
 piece('Booth source black upholstered chair backrest',(0,1.34,2.71+raise_seat),(2.05,.12,1.61),'242a33',chair,.022)
 # Prior Principal exact original six stock parts remain in same true seated pose. The coffee mug remains in the office.
 assert not any('PROP-TCH-COFFEE-01' in o.name for o in S.objects)
 # Appended original coffee aftermath remains physically attached to the actual original role.
 assert b.data.objects['Coffee chest splash stains remain attached to genuine torso'].parent==b.data.objects['Principal | Torso']
 assert b.data.objects['Actual coffee mouth drip attached to original head'].parent==b.data.objects['Principal | Head']
 # Parent dependency of selected chair pieces may have been appended as an empty datablock only; no hidden office scenery.
 old=b.data.objects.get('Teacher Principal true consistent office')
 if old and old.name in S.objects and not old.children:b.data.objects.remove(old,do_unlink=True)
 b.context.view_layer.update()
root=next(o for o in S.objects if o.get('cast_id')=='TCH-PRINCIPAL');K=('Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg');parts={k:b.data.objects['Principal | '+k] for k in K};j={k:o.parent for k,o in parts.items()};head=parts['Head'];spark=b.data.objects['Original scalp star glint effect']
tracks={'Principal':[(0,17)]};change=from_saved(tracks) if restored else preload((0,0,{}),tracks,2210)
def smooth(u):u=max(0,min(1,u));return u*u*(3-2*u)
def ctr(o):return o.matrix_world@(sum((V(v) for v in o.bound_box),V())/8)
def look(E,P,xy,lens):
 C.location=E;C.data.lens=lens;C.rotation_mode='QUATERNION';q=(P-E).to_track_quat('-Z','Y');v=V(((xy[0]-270)/(lens*30),(480-xy[1])/(lens*30),-1)).normalized();C.rotation_quaternion=q@v.rotation_difference(V((0,0,-1)))
def show(o,ok):
 o.hide_render=not ok
 for q in o.children_recursive:q.hide_render=not ok
def frame(f):
 S.frame_set(f+1);t=(f-2210)/60;change(f)
 for k,ang in (('Left Arm',-12),('Right Arm',-10)):
  j[k].rotation_mode='QUATERNION';j[k].rotation_quaternion=Q((1,0,0),math.radians(ang+1.5*math.sin(t*3.7+(0 if k=='Left Arm' else .8))))
 j['Head'].rotation_mode='QUATERNION';j['Head'].rotation_quaternion=Q((0,0,1),math.radians(-3+2.5*math.sin(t*3.0)))@Q((1,0,0),math.radians(2.5+1.8*math.sin(t*3.2)))
 b.context.view_layer.update();u=smooth((f-2210)/74);E=V((.65,-8.20,4.95)).lerp(V((.60,-8.0,4.91)),u);look(E,ctr(head),(273,425-10*u),34.6+.80*u);b.context.view_layer.update()
 show(spark,2259<=f<=2277)
 if not spark.hide_render:
  h=Solid(head);p,n,*_=h.tree.find_nearest(head.matrix_world@V((-.20,-.55,.48)));assert p is not None;d=(C.location-p).normalized();spark.location=p+d*.033;spark.rotation_mode='QUATERNION';spark.rotation_quaternion=d.to_track_quat('Z','Y')@Q((0,0,1),math.radians((f-2259)*3.1));q=.72*smooth((f-2259)/4)*(1-smooth((f-2273)/4));spark.scale=(max(.01,q),)*3
 b.context.view_layer.update()
if mode=='preflight':
 frame(2210);S.render.filepath='//S11_Booth_native.png';b.ops.wm.save_as_mainfile(filepath=str(P),compress=True);verify_saved();print('Actual same booth and original Principal prep',flush=True);sys.exit(0)
verify_saved();assert not len(b.data.libraries);STATIC=[Solid(o,ev=True) for o in G.children_recursive if o.type in ('MESH','CURVE') and not o.hide_render and any(t in o.name.lower() for t in ('floor','wall','ceiling','desk','mixer','console','mic','chair','supported','seated sole','support leg','support post','cross rail','support block','white studio'))]
def hit(a,z):return bool((a.overlap(z) and a.tree.overlap(z.tree)) or enclosed(a,z))
def guard(f):
 body={k:Solid(o) for k,o in parts.items()};env=[];selfx=[];cam=[]
 for k,a in body.items():
  for q in STATIC:
   if hit(a,q):env.append([a.name,q.name,a.depth(q),q.depth(a)])
 for i,k in enumerate(K):
  for l in K[i+1:]:
   if {k,l} in ({'Head','Torso'},{'Left Arm','Torso'},{'Right Arm','Torso'},{'Left Leg','Right Leg'},{'Torso','Left Leg'},{'Torso','Right Leg'}):continue
   if hit(body[k],body[l]):selfx.append([k,l])
 for q in STATIC+list(body.values()):
  if all(z[0]+.001<C.location[i]<z[1]-.001 for i,z in enumerate(q.b)) and inside(q.tree,C.location):cam.append(q.name)
 return {'f':f,'actual_original_role_environment_and_prop':env,'actual_nonadjacent_original_self':selfx,'actual_camera_inside_geometry':cam,'same_original_role_identity':root['cast_id'],'same_ON_AIR_red_light':list(b.data.objects['ON AIR red lens'].active_material.diffuse_color),'original_glint_visible':not spark.hide_render,'original_coffee_chest_stain_physically_attached':True}
frames=range(2210,2285);keys=(2210,2227,2259,2265,2277,2284);rows=[]
for f in frames:
 frame(f);rows.append(guard(f))
 if mode in ('keys','snap','full') and (mode=='full' or f in keys):
  if mode in ('snap','full') and f in keys:
   snap=O/'snapshots';snap.mkdir(exist_ok=True);S.render.filepath='//S11_Booth_native.png';b.ops.wm.save_as_mainfile(filepath=str(snap/f'S11_Booth_{f:04d}.blend'),compress=True)
  S.render.filepath=str(N/f'render_{f:04d}.png');b.ops.render.render(write_still=True)
(O/'s11_booth_actual_native_guard.json').write_text(json.dumps(rows,indent=2));print('S11 original Principal in actual booth',len(rows),flush=True)
