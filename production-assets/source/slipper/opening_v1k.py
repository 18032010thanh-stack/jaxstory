"""Shared set and construction helper; not a separate approved shot."""
import os,sys,json,math,hashlib,random
import numpy as np
from pathlib import Path
from mathutils import Vector as V,Quaternion as Q,Matrix as M
from bpy_extras.object_utils import world_to_camera_view
import bpy as b
BASE=Path(__file__).resolve().parent; ROOT=BASE.parent; REPO=Path(os.environ.get('JAX_STORYTIME_REPO',str(ROOT/'repo'))).resolve()
sys.path[:0]=[str(BASE),str(REPO/'scripts'),str(REPO/'lab/v2')]
import stage as st,face,shared_cast as cast
rad=math.radians
ARGS=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
MODE=ARGS[0] if ARGS else 'keys'
FARGS=[int(f) for f in ARGS[1:]]
NATIVE=BASE/os.environ.get('SL01_OUT','render/SL01-K'); NATIVE.mkdir(exist_ok=True,parents=True)
CAL=json.loads((BASE/'audit'/'calib_c.json').read_text())
def sig_r6_study(role):
 d=json.loads((REPO/'assets/cast/jax/avatar.json').read_text())['parts']
 result=[]; piv=[]
 for n,k in d.items():
  jo=b.data.objects[role+' '+n];o=b.data.objects[role+' | '+n]
  assert jo.parent==b.data.objects[role] and o.parent==jo
  pairs=[(o.data.vertices[i].co,st.xyz(v)) for i,v in enumerate(k['verts'])]
  g=max((p-q).length for p,q in pairs)
  shift=(jo.location-st.xyz(k['pivot'])).length
  centers=(o.location-(st.xyz(k['center'])-st.xyz(k['pivot']))).length
  assert g<2e-6 and shift<2e-6 and centers<2e-6, (role,n,g,shift,centers)
  topo_pass=all(tuple(o.data.polygons[i].vertices)==tuple(reversed(poly)) for i,poly in enumerate(k['faces']))
  assert topo_pass
  result.append(dict(part=n,verts=len(pairs),raw_geom_delta=g,pivot_delta=shift,center_delta=centers,topology=True))
  piv.append((n,list(jo.location)))
 return dict(role=role,pose='original six rigid part transform domains',size=list(b.data.objects[role].scale),parts=result)
def dad_rest():
 a=b.data.objects['DAD | R6']; data=[]
 for q in sorted(a.data.bones,key=lambda x:x.name):
  data.append((q.name,q.parent.name if q.parent else None,list(q.head_local),list(q.tail_local),[list(r) for r in q.matrix_local]))
 return hashlib.sha256(json.dumps(data,separators=(',',':')).encode()).hexdigest()
FACERES={'Jax':[39,5,102,19,17,115],'Mom':[59,24,47,115,39]}
face.tracks={name:list(enumerate(ids)) for name,ids in FACERES.items()}
panel=face.open_panel(BASE/'Misc')
st.start('lab/Dad-Tank-V2.blend')
dad_signature_before=dad_rest()
S=st.S;camera=st.cam
for ob in list(S.objects):
 if ob!=camera:
  ob.hide_render=True; ob.hide_viewport=True
S.render.engine='BLENDER_WORKBENCH'
S.render.resolution_x=int(os.environ.get('SL_WIDTH','432'));S.render.resolution_y=round(S.render.resolution_x*16/9)
S.render.resolution_percentage=100
S.render.fps=60
S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGB';S.render.image_settings.compression=12
S.display.render_aa='FXAA'
D=S.display.shading;D.light='FLAT';D.color_type='TEXTURE'
D.show_cavity=True;D.cavity_type='WORLD';D.cavity_ridge_factor=.25;D.cavity_valley_factor=.23
D.show_shadows=False;D.show_specular_highlight=False
S.world.color=(.74,.71,.65)
S.view_settings.view_transform='Standard';S.view_settings.look='None'
S.view_settings.exposure=0
camera.data.clip_start=.025;camera.data.clip_end=120
camera.data.type='PERSP';camera.data.sensor_fit='VERTICAL';camera.data.sensor_height=32
A=cast.actor('Jax',size=.92,wardrobe='black',crown='jax')
# Cosmetic silhouette only: copy the imported black crown mesh, sweep its points 
# left and reduce overly triangular tips against the source close framing.
wig=b.data.objects['Jax hair'];wig.data=wig.data.copy()
for v in wig.data.vertices:
 x,y,z=v.co
 amount=max(0,z-.42)
 v.co.x=x-.148*amount
 v.co.z=z-.288*amount
P=cast.actor('Mom',size=.95,wardrobe='mint',crown='platinum')
J=cast.specs('Jax'); Jm=cast.specs('Mom')
mat_face=face.attach(panel)
RIG={'cast':[sig_r6_study('Jax'),sig_r6_study('Mom')], 'original_dad_rest_before':dad_signature_before,
     'original_dad_rest_after':dad_rest(), 'freestyle_new_rig':False, 'face_source':'MrXen0 Misc only / studio branch'}
assert RIG['original_dad_rest_before']==RIG['original_dad_rest_after']
(NATIVE/'rig_check.json').write_text(json.dumps(RIG,indent=2))
face_cache=None
def setface(j,m):
 global face_cache
 if face_cache==(j,m):return
 face.tracks={'Jax':[(0,j)],'Mom':[(0,m)]};mat_face(0);face_cache=(j,m)
def set_hidden(root,hidden):
 for o in [root,*root.children_recursive]:o.hide_render=hidden;o.hide_viewport=hidden
def material(name,file,col):
 m=st.mat(name,col);nt=m.node_tree
 image=nt.nodes.new('ShaderNodeTexImage');image.image=b.data.images.load(str(BASE/'fabric'/file),check_existing=True)
 image.image.pack();image.extension='REPEAT';nt.nodes.active=image
 nt.links.new(image.outputs['Color'],nt.nodes['Principled BSDF'].inputs['Base Color'])
 return m
oak=material('Authored amber oak','oak.jpg',(.5,.29,.14))
red=material('Authored red painted wood','red_wood.jpg',(.68,.1,.045))
WARM='f0e9d8';W='fbf8ee';WALL='ece5d4';OFF='e8e6db'
def X(p,dims,c,r=0.015,name='Piece',pa=None):return st.part(pa,p,dims,c,r,name=name)
def tiled(p,dims,wood=oak,direction=0,name='Wood',stretch=6.0,pa=None,r=.008,offset=0.0):
 ob=X(p,dims,wood,r,name,pa)
 # Need unique UVs; original templates may share mesh references.
 ob.data=ob.data.copy()
 uv=ob.data.uv_layers.active or ob.data.uv_layers.new()
 for f in ob.data.polygons:
  nd=max(range(3),key=lambda i:abs(f.normal[i]))
  i,j=(0,1) if nd==2 else ((0,2) if nd==1 else (1,2))
  if direction and nd==2:i,j=j,i
  for l in f.loop_indices:
   q=ob.data.vertices[ob.data.loops[l].vertex_index].co
   uv.data[l].uv=(q[i]/stretch+.5+offset,q[j]/(stretch*.64)+.5+.38*offset)
 return ob
home=st.empty('Self-built entry / working SL01 room')
# Architectural floor and view behind the staircase. No furnished-mesh imports.
tiled((0,0,-.13),(36,30,.244),direction=1,name='Oak floor long grain',stretch=10,pa=home)
X((0,8.15,4.75),(31,.25,9.5),'e8e5d7',.0,'Lounge back',home)
X((-9.55,.1,4.75),(.25,19,9.5),'e7e7d7',0,'Lounge left',home)
X((0,0,9.52),(30,18,.22),'f6f3e9',.0,'Warm ceiling',home)
X((0,7.98,.205),(31,.14,.41),'f4f2e7',0,'Skirting',home)
def ceiling_light(x,y):
 X((x,y,9.375),(1.28,1.04,.07),'fffefb',.056,'Soft ceiling panel',home)
for x,y in [(-4,4),(.7,3),(-5,0),(4,-.6)]:ceiling_light(x,y)
def wood_table(x,y,w=4,d=2.3):
 tiled((x,y,2.53),(w,d,.125),name='Self-built table top',pa=home)
 for x1 in [x-w*.43,x+w*.43]:
  for y1 in [y-d*.39,y+d*.39]:tiled((x1,y1,1.24),(.19,.19,2.48),name='Table leg',pa=home)
wood_table((.6),6.7,2.4,1.9)
# correctly distant pale kitchen doorway, fridge and low sofa glimpsed past Jax.
X((.75,7.83,5.2),(2.8,.19,4.35),'d9dfd6',.0,'Pale kitchen opening',home)
X((.20,7.61,4.56),(1.52,.18,2.85),'93bdcf',.0,'Distant blue kitchen glass',home)
X((2.22,7.36,2.61),(1.57,1.10,5.14),'d8dbd9',.045,'Self-built fridge',home)
X((2.22,6.79,3.35),(1.53,.029,.035),'aeb6b5',0,'Fridge door break',home)
X((2.75,6.76,3.79),(.081,.052,.75),'9aa1a2',.014,'Fridge handle',home)
# sofa shape deliberately no downloaded catalogue: three off-white fabric blocks and stitched pillow seams
def sofa(x,y,w=7):
 X((x,y,.51),(w,.86+1.56,1.0),'ddd8cc',.22,'Sofa platform',home)
 X((x,y+.86,1.46),(w,.72,1.94),'e6e1d5',.32,'Sofa back',home)
 for i in [-1,0,1]:
  X((x+i*w*.269,y-.23,1.05),(w*.264,1.63,.36),'f1ede2',.153,'Sofa seat cushion',home)
  X((x+i*w*.269,y+.52,1.72),(w*.267,.44,1.32),'ece8dd',.17,'Sofa back cushion',home)
 for i in [-1,1]:X((x+i*w*.451,y,1.17),(w*.102,2.3,1.52),'e2ded2',.21,'Sofa arm',home)
sofa(-.42,4.86,5.2)
X((-.08,6.74,4.25),(3.76,.18,1.73),'1d2223',.03,'TV frame',home)
X((-.08,6.635,4.25),(3.58,.025,1.57),'3986b8',.014,'TV blue screen',home)
def plant(x,y,z):
 st.disc(home,(x,y,z+.37),.47,.72,'c17942')
 for i in range(9):
  t=i*2.399; p=V((x+.42*math.cos(t),y+.37*math.sin(t),z+1.22+.19*(i%3)))
  o=st.oval(home,p,(.34,.14,1.24+.15*(i%3)),('6ebd28','50a91d','3a911c')[i%3])
  o.rotation_euler=V((.45*math.cos(t),.45*math.sin(t),1)).to_track_quat('Z','Y').to_euler()
plant(1.78,5.65,1.1)

# Staircase rises from near right to rear right in the opening camera.
groundshoe=V(CAL['hero'])
depth=.947;rise=(groundshoe.z-.013)/3
lowx=groundshoe.x-2.28*depth
y1=groundshoe.y+.47;y0=y1-4.18
floor_width=y1-y0; stair_mid=(y0+y1)/2
nsteps=12; stairs=[]; entry_before=set(b.data.objects)
for i in range(nsteps):
 xx=lowx+(i+.5)*depth; z=(i+1)*rise
 X((xx,stair_mid,z*.5-.03),(depth+.012,floor_width,z-.055),WARM,0,f'White closed riser {i}',home)
 tiled((xx,stair_mid,z-.049),(depth+.047,floor_width+.045,.114),direction=1,pa=home,stretch=5.9,name=f'Amber tread {i}',offset=i*.109)
 stairs.append((xx,z))
# Upright rail shape has a few relatively stout white posts, not busy repeating rods.
for i in [4,7,10,11]:
 xx=2.19 if i==4 else lowx+(i+.20)*depth;z=(i+1)*rise
 h=5.489+.611*(xx-.79)-z
 for yy in [-4.26]:
  X((xx,yy,z+h*.5),(.216,.236,h),'f7f4e8',.008,'Square painted baluster',home)
for yy in [-4.26]:
 a=V((.79,yy,5.489));xx=lowx+11.26*depth;z=V((xx,yy,5.489+.611*(xx-.79)))
 ob=tiled((a+z)*.5,((z-a).length,.205,.22),direction=0,pa=home,stretch=4.8,name='Rail warm wood')
 ob.rotation_euler.y=-math.atan2(z.z-a.z,z.x-a.x)
# Partial wall beside far posts and picture when viewed around the turn.
X((9.7,4.01,3.35),(6.35,.16,6.70),WALL,0,'Stair side return',home)
X((12.4,1.35,6.5),(1.55,5.12,13),WARM,0,'Upper landing',home)
# Mount the filled stair to a rigid architecture anchor: source nosings run
# further across the portrait plane, instead of the near-vertical crop in E.
stair_objects=set(b.data.objects)-entry_before
rot_a=rad(22)
b.context.view_layer.update()
pivot=st.empty('Fixed architecture / stair orientation',groundshoe)
for ob in stair_objects:
 if ob.type!='MESH':continue
 oldmat=ob.matrix_world.copy()
 b.context.view_layer.update()
 ob.parent=pivot
 ob.matrix_world=oldmat
pivot.rotation_euler.z=rot_a
# Existing, documented small external special prop, no new remote file access.
old=BASE/'assets/special/flip-flops.glb'
assert hashlib.sha256(old.read_bytes()).hexdigest()=='a2a7e6d59d6aba30ebff334d26b2a3628e05b3661f514af633f342b83d426e6f'
before=set(b.data.objects)
b.ops.import_scene.gltf(filepath=str(old))
added=set(b.data.objects)-before
b.context.view_layer.update()
raw={}
for o in added:
 if o.type=='MESH' and (o.name.startswith('Box003') or o.name.startswith('Line005')):
  raw[o.name.split('.')[0]]=(o.data.copy(),o.matrix_world.copy())
for o in added:b.data.objects.remove(o,do_unlink=True)
assert set(raw)=={'Box003','Line005'}
overall=[mw@v.co for me,mw in raw.values() for v in me.vertices]
lo=V([min(v[k] for v in overall) for k in range(3)]);hi=V([max(v[k] for v in overall) for k in range(3)])
ctr=(lo+hi)*.5; span=hi-lo
shoe=st.empty('Hero blue slipper / one cleaned sourced primitive')
for name,(me,mw) in raw.items():
 o=st.link(b.data.objects.new('Slipper sole' if name.startswith('Box') else 'Slipper strap',me));o.parent=shoe
 for v in me.vertices:
  q=mw@v.co-ctr
  v.co=(q.x/span.x*1.12,q.y/span.y*.558,(q.z+span.z*.5)/span.z*.194)
 me.materials.clear();me.materials.append(st.color('0784c5' if name.startswith('Box') else '63768a'))
 for f in me.polygons:f.material_index=0
 o['source']='Poly by Google, Flip flops, CC BY 3.0, https://poly.pizza/m/aIMn3mC1FJ-'
# The magic rim stays a style effect; no copied video pixels.
sole=next(o for o in shoe.children if o.name=='Slipper sole')
glow_mesh=sole.data.copy();glow=st.link(b.data.objects.new('Magic rim / stage proof',glow_mesh));glow.parent=shoe
glow.scale=(1.057,1.105,.61);glow.location.z=-.01
glow_mesh.materials.clear();glow_mesh.materials.append(st.color('f3d36e'))
# Printable graphic on the rigid shoe top; only a flat, authored mint paw pictogram.
# Donor's actual sole mesh is ~.015 units thin; expose the source-like rounded
# rubber lip in every state by deepening its existing mesh thickness, not replacing it.
boundsz=[v.co.z for v in sole.data.vertices];zlo,zhi=min(boundsz),max(boundsz)
for v in sole.data.vertices:v.co.z=.004+.070*(v.co.z-zlo)/(zhi-zlo)
for v,sv in zip(glow_mesh.vertices,sole.data.vertices):v.co.z=sv.co.z
for v in next(o.data.vertices for o in shoe.children if o.name=='Slipper strap'):
 v.co.z+=.021
wear_z=max(v.co.z for v in sole.data.vertices)
dog=st.disc(shoe,(-.24,.021,wear_z+.002),.103,.009,'9ad9cf')
dog.scale.y=.68
magic_print=[dog]
for dx,dy in [(-.35,-.055),(-.39,0),(-.38,.06),(-.332,.11)]:
 magic_print.append(st.disc(shoe,(dx,dy,wear_z+.003),.025,.009,'9ad9cf'))

def sm(x):x=max(0,min(1,x));return x*x*(3-2*x)
def e(f,a,b):return sm((f-a)/(b-a))
def cat(t,a,b):return V(a).lerp(V(b),t)
def setcam(eye,aim,lens):
 camera.location=eye;camera.rotation_euler=(V(aim)-V(eye)).to_track_quat('-Z','Y').to_euler()
 camera.data.lens=lens;camera.data.shift_x=0;camera.data.shift_y=0
def land(p):
 q=world_to_camera_view(S,camera,V(p));return [round(float(q.x),5),round(1-float(q.y),5),round(float(q.z),5)]
def pose_xyz(o,xyz):
 o.rotation_mode='XYZ';o.rotation_euler=tuple(rad(v) for v in xyz)
PIV=-.5,0,-1.5
WRIST_PAD=V((.0,-.045,-.063))
PIN_RELATIVE=None
def hand_q(pos_world,anchor_local=PIV):
 p=(A.matrix_world @ M.Translation(J['Left Arm'].location)).translation
 v=A.matrix_world.to_quaternion().inverted()@(V(pos_world)-p)
 return V(anchor_local).rotation_difference(v)
def attach_position():
 return J['Left Arm'].matrix_world@V(PIV)
HOLD_YAW=rad(64);HOLD_PITCH=rad(6);HOLD_PITCH_Y=0
PALM_X,PALM_Y,PALM_DEPTH=.285,.592,-1.
GRIP_LOCAL=V((.175,0,.142))
def holdpars(params):
 global HOLD_YAW,HOLD_PITCH,HOLD_PITCH_Y,PALM_X,PALM_Y,PALM_DEPTH,GRIP_LOCAL
 y,p,r,x,v,depth,grip=params
 HOLD_YAW,HOLD_PITCH,HOLD_PITCH_Y=rad(y),rad(p),rad(r)
 PALM_X,PALM_Y,PALM_DEPTH=x,v,depth;GRIP_LOCAL=V((grip,0,.142))
def hold_rot():
 return Q((0,0,1),HOLD_YAW)@Q((1,0,0),HOLD_PITCH)@Q((0,1,0),HOLD_PITCH_Y)
if MODE in ('motion','keys') and (BASE/'audit'/'palmfit_J_selected.json').exists():
 holdpars(json.loads((BASE/'audit'/'palmfit_J_selected.json').read_text())['params'])
def prop_follow(f):
 b.context.view_layer.update()
 h=e(f,77,82)
 q=J['Left Arm'].matrix_world.to_quaternion()
 ground=Q((0,0,1),restrot[2])
 if f<=77:
  shoe.location=rest;shoe.rotation_euler=restrot
 else:
  goal=q@PIN_RELATIVE if PIN_RELATIVE is not None else hold_rot()
  orient=ground.slerp(goal,h)
  palm=attach_position()+q@WRIST_PAD
  # One continuous palm-space point; the shoe never moves independently of this
  # after contact. At early lift choose orientation changes that maintain this pin.
  shoe.location=palm-orient@GRIP_LOCAL
  shoe.rotation_euler=orient.to_euler()
def sq_wave(x):return math.sin(x*math.pi)
rest=tuple(groundshoe)
restrot=(0,0,rad(23))
def pose_floor(f):
 b.context.view_layer.update()
 # Source intent: Mom leaving hands clear; Jax eyes trail prop before turning head,
 # momentary stop on the tread then purposeful pick. Not constant bobbing.
 # A tiny first shift left, right-step into place during camera push, hold on reach.
 step=e(f,18,50)
 shift=e(f,0,17)
 reach=e(f,61,77);lift=e(f,77,88)
 x,y=CAL['rows'][f]['pos']
 # Reach correction occurs before the contact stance is planted, not via hand
 # displacement, bone stretch or a late root teleport.
 yaw=-4.3-2.7*step-1.0*reach
 t77=CAL['rows'][77]['pos']; q77=Q((0,0,1),rad(-8.0))
 shoulder77=V((t77[0]+.115,t77[1]-.037,3*.92))+q77@V((-.92,0,.46))
 target=V(rest)+Q((0,0,1),restrot[2])@GRIP_LOCAL
 d0=target-shoulder77
 rr=(V(PIV)*.92+WRIST_PAD).length
 rxy=math.sqrt(max(0,rr*rr-d0.z*d0.z))
 dx=V((d0.x,d0.y,0)); adjust=dx*(1-rxy/max(dx.length,1e-5))
 # Lock where the leg is out of crop rather than moving the foot to reach.
 frozen=e(f,74,80);x=x*(1-frozen)+t77[0]*frozen;y=y*(1-frozen)+t77[1]*frozen
 correction=e(f,62,77)*adjust
 A.location=(x+.115*e(f,48,75)+correction.x,y-.037*e(f,57,75)+correction.y,3*.92)
 pose_xyz(A,(0,0,yaw))
 # Eyes and just a 3-frame look-down first; stay down as the palm searches.
 # Release the held gaze after contact then tilt up into the delighted old-misc smirk.
 tilt=-1+25*e(f,51,57)-22*e(f,74,80)-2*e(f,82,89)
 pose_xyz(J['Head'],(tilt,0,4-12*e(f,49,60)+15*e(f,73,81)))
 pose_xyz(J['Right Arm'],(2.0+7*step*(1-reach),-2,2))
 for k,s in [('Left Leg',-1),('Right Leg',1)]:
  pose_xyz(J[k],(s*13*sq_wave(step)-s*5*sq_wave(shift),0,0))
 yy=.65+.48*e(f,25,57);px=.61-.028*e(f,0,18)+.279*e(f,19,50)
 P.location=(screen_x_at_y(px,yy,4.48),yy,3*.95)
 pose_xyz(P,(0,0,159-9*e(f,0,49)))
 pose_xyz(Jm['Head'],(1,0,4))
 pose_xyz(Jm['Left Leg'],(13*sq_wave(e(f,1,26))-9*sq_wave(e(f,25,54)),0,0))
 pose_xyz(Jm['Right Leg'],(-13*sq_wave(e(f,1,26))+9*sq_wave(e(f,25,54)),0,0))
 pose_xyz(Jm['Left Arm'],(-7*sq_wave(e(f,3,28))+5*sq_wave(e(f,26,53)),0,0))
 pose_xyz(Jm['Right Arm'],(6*sq_wave(e(f,1,26))-5*sq_wave(e(f,25,55)),0,0))
 setface(39 if f<51 else 5,59)
 b.context.view_layer.update()
 base=Q((1,0,0),rad(-6*sq_wave(step)))
 gather=hand_q(target,V(PIV)+WRIST_PAD/.92)
 raised=hand_q(ray_to_palm(PALM_X,PALM_Y))
 q=base.slerp(gather,reach).slerp(raised,lift)
 J['Left Arm'].rotation_mode='QUATERNION';J['Left Arm'].rotation_quaternion=q
 set_hidden(glow,f>=78)
 for decal in magic_print:set_hidden(decal,f>=78)
 prop_follow(f)
def screen_x_at_y(x,worldy,h):
 m=camera.matrix_world; C=m.translation
 rr=m.to_quaternion()@V((1,0,0)); fd=m.to_quaternion()@V((0,0,-1))
 ratio=camera.data.lens/32*16/9
 z=(x-.5)/ratio; d=V((0,worldy-C.y,h-C.z))
 return C.x+(z*fd.dot(d)-rr.dot(d))/(rr.x-z*fd.x)
def ray_to_palm(x,y):
 m=camera.matrix_world; p=(A.matrix_world @ M.Translation(J['Left Arm'].location)).translation
 k=camera.data.lens/32
 fv=camera.data.view_frame(scene=S)
 lo=V((min(t.x for t in fv),min(t.y for t in fv),fv[0].z))
 hi=V((max(t.x for t in fv),max(t.y for t in fv),fv[0].z))
 d=(m.to_quaternion()@V((lo.x+(hi.x-lo.x)*x,lo.y+(hi.y-lo.y)*(1-y),lo.z))).normalized()
 off=m.translation-p;r=.92*V(PIV).length
 q=d.dot(off);det=q*q-off.dot(off)+r*r
 t=-q+PALM_DEPTH*math.sqrt(max(0,det))
 return m.translation+d*t
def opening_camera(f):
 row=CAL['rows'][f]
 eye=V(row['eye']); aim=V(row['aim'])
 fw=(aim-eye).normalized()
 pull=.48*e(f,58,77)+.34*e(f,77,93)
 eye-=fw*pull
 # Original shot has a graceful reveal pull-back, no lens whip.
 setcam(eye,aim,row['lens'])
 camera.data.shift_y=-.026*e(f,77,94)
def line_meta(f):
 q=J['Left Arm'].matrix_world.to_quaternion()
 pin_error=(shoe.location+shoe.rotation_euler.to_quaternion()@GRIP_LOCAL-(attach_position()+q@WRIST_PAD)).length
 return dict(source_frame=f,pts=f/60,carrier='STAIR' if f<=77 else 'JAX_LEFT_ARM',palm_pin_error=pin_error,
    world_palm=[round(x,4) for x in attach_position()],world_prop=[round(x,4) for x in shoe.location],
    screen={'hero':land(shoe.location), 'jax_eye':land(J['Head'].matrix_world@V((0,-.52,.46))),
            'mom_eye':land(Jm['Head'].matrix_world@V((0,-.52,.48))),
            'rail_post_foot':land(pivot.matrix_world@V((2.19,-4.26,5*rise))-pivot.matrix_world.to_quaternion()@groundshoe), 'rail_near_end':land(pivot.matrix_world@V((.79,-4.26,5.489))-pivot.matrix_world.to_quaternion()@groundshoe)},
    lens_mm=camera.data.lens, camera=[round(x,4) for x in camera.location])
def saved_file(name):
 # Render through the real scene. Text/captions will be checked separately at the assembled shot gate.
 S.render.filepath=str(NATIVE/name);b.ops.render.render(write_still=True)
def cast_board():
 set_hidden(home,True);set_hidden(shoe,True)
 S.render.resolution_x=760; S.render.resolution_y=720
 A.location=(-2.55,0,3*.92);P.location=(2.55,0,3*.95)
 for o in (A,P,*J.values(),*Jm.values()):pose_xyz(o,(0,0,0))
 setface(39,59)
 camera.data.type='ORTHO';camera.data.ortho_scale=10.6
 for angle in [0,90,180]:
  h=rad(angle)
  # Both actors rotate in place for separated but matched views.
  pose_xyz(A,(0,0,h*180/math.pi));pose_xyz(P,(0,0,h*180/math.pi))
  setcam((0,-19,4.9),(0,0,3.12),45)
  saved_file(f'cast_{angle:03}.png')
def model_fit():
 f=92;opening_camera(f);pose_floor(f);b.context.view_layer.update()
 arot=A.matrix_world.to_quaternion()
 shoulder=(A.matrix_world@M.Translation(J['Left Arm'].location)).translation
 std=arm_tip=V(PIV)
 cmat=camera.matrix_world.inverted();fv=camera.data.view_frame(scene=S);z0=fv[0].z
 x0=min(v.x for v in fv);x1=max(v.x for v in fv);y0=min(v.y for v in fv);y1=max(v.y for v in fv)
 vertices=np.array([list(v.co) for v in sole.data.vertices],dtype=float)
 palm=np.array([(x,y,-1.5) for x in (-1.,0.) for y in (-.5,.5)])
 E=np.array([list(m) for m in cmat]); rm=E[:3,:3]; trans=E[:3,3]
 def p(v,o,a,ret=False):
  mat=np.array([list(r) for r in o.to_matrix()])
  q=(v @ mat.T + np.array(a))@rm.T+trans
  x=(q[:,0]*z0/q[:,2]-x0)/(x1-x0);y=1-(q[:,1]*z0/q[:,2]-y0)/(y1-y0)
  return np.array([x.min(),y.min(),x.max(),y.max()]),-q[:,2].mean()
 def fit(ps):
  holdpars(ps); q=arot@hand_q(ray_to_palm(PALM_X,PALM_Y))
  wrist=shoulder+q@std*.92
  ss=hold_rot()
  cent=wrist+(q@V((0,-.045,-.063)))-(ss@GRIP_LOCAL)
  blue,depth=p(vertices,ss,cent)
  glove,_=p(palm*.92,q,shoulder)
  target=np.array([.1991,.6367,.5069,.7331])
  # All coordinates from visible source F92, using only geometry as shortlist,
  # final comparison uses rendered on-screen visible region.
  residual=np.r_[(blue-target)*np.array([1.65,1.95,1.65,1.95]),
      (glove-np.array([.12,.510,.443,.742]))*np.array([.46,.58,.46,.53]),
      (max(0,1.82-depth)*.25),(max(0,depth-2.9)*.30)]
  return float(np.linalg.norm(residual)),blue.tolist(),glove.tolist(),float(depth)
 seed=random.Random(72291)
 seeds=[[64,6,0,.288,.592,-1,.175],[70,-28,-20,.312,.605,-.90,.15],[68,20,24,.31,.608,-.9,.16],[46,0,-25,.31,.604,-.9,.099],[87,-35,24,.333,.604,-.88,.10]]
 l0=[29,-47,-44,.195,.49,-1,.025];hi=[112,47,44,.43,.69,-.66,.35]
 out=[]
 for ss in seeds:
  s=ss.copy();v=fit(s)[0]
  for size in [1.,.62,.32,.14,.065]:
   step=np.array([9,9,8,.018,.018,.047,.047])*size
   for _ in range(96):
    candidate=[max(l,min(h,x+seed.gauss(0,k))) for x,k,l,h in zip(s,step,l0,hi)]
    vc=fit(candidate)[0]
    if vc<v:s=candidate;v=vc
  err,blue,glove,depth=fit(s)
  out.append({'params':s,'err':err,'ambient_blue_bbox':blue,'estimated_forearm_bbox':glove,'shoe_depth':depth})
 out.sort(key=lambda v:v['err'])
 (NATIVE/'palmfit_options.json').write_text(json.dumps(out,indent=2))
 for i,v in enumerate(out):
  holdpars(v['params']);opening_camera(f);pose_floor(f);saved_file(f'opt{i}.png')

