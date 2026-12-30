"""Teacher S04 school landing phone call, F578–671. Original prop/UI and exact owner C6 body. Whole S04 narrative includes school and pupil response."""
from pathlib import Path
import sys,json,math,bmesh
import bpy as b
from mathutils import Vector as V,Quaternion as Q
from bpy_extras.object_utils import world_to_camera_view
D=Path(__file__).resolve().parent;T=D.parent;sys.path[:0]=[str(T),str(T/'scene01_work'),str(T/'scene03_work')]
from sets_and_cast import init,st,empty,piece,word,ellipse,cyl,tube,simple_mesh,tex_material
from use_cast_c6 import load_cast,authentic_faces
from sh01_solid_guard import Solid
from containment import enclosed,inside
from singing_fx import show
args=sys.argv[sys.argv.index('--')+1:];mode=args[0] if args else 'keys';O=D/(args[1] if len(args)>1 else 'scene04_r1');O.mkdir(exist_ok=True);N=O/'native';N.mkdir(exist_ok=True)
S,C,panel=init({'Davis':[1,126]})
for o in tuple(S.objects):
 if o!=C:b.data.objects.remove(o,do_unlink=True)
S.frame_start=579;S.frame_end=672
sl=b.context.preferences.studio_lights.load(str(T/'ClassScreenSoft.sl'),type='STUDIO');S.display.shading.studio_light=sl.name;S.display.shading.show_shadows=True;S.display.shading.shadow_intensity=.09;S.display.shading.show_cavity=True;S.display.shading.cavity_type='WORLD';S.display.shading.cavity_valley_factor=.31;S.view_settings.exposure=-.17
G=empty('Westview real second-floor stair landing')
PAT=.36
floor=piece('School second floor gray landing slab',(0,1.13,PAT/2),(14.6,3.38,PAT),'a5aeb2',G,.006)
# Whole physical stair flight, built now from source S05 wider reveal. S04 sees only the top.
# Keep exact S04 top landing, actor/prop positions; each tread uniform rise/run down to real lower floor.
FRONT=-.56;RISER=.62;RUN=.70;NUM=12;LOW=PAT-NUM*RISER
piece('Yellow landing actual leading edge strip',(0,FRONT+.025,PAT+.005),(14.52,.085,.01),'f5dd22',G,.002)
for i in range(1,NUM):
 y=FRONT-RUN*(i-.5);top=PAT-RISER*i
 tread=piece(f'Gray physical stair tread {i:02d}',(0,y,(LOW+top)/2),(14.60,RUN,top-LOW),'969fa4',G,.006)
 # Real directional vertical riser paint, subtly darker than the tread; constant set material for all scenes.
 if i>=8:
  shade=st.color('626f78');tread.data.materials.append(shade);ix=len(tread.data.materials)-1
  for p in tread.data.polygons:
   if p.normal.y<-.70:p.material_index=ix
 piece(f'Yellow physical stair leading edge {i:02d}',(0,y-RUN/2+.025,top+.005),(14.52,.085,.010),'f5dd22',G,.001)
bottom_start=FRONT-RUN*(NUM-1)
piece('Lower physical stairwell landing floor',(0,(bottom_start-13.4)/2,LOW-.10),(14.6,bottom_start+13.4,.20),'b6b1a0',G,.003)
piece('Yellow lower landing strip',(0,bottom_start-.032,LOW+.005),(14.52,.085,.01),'f5dd22',G,.002)
# Real enclosed mint hallway, rear window opening and original simple outdoor foliage.
wall_y=2.92;inner_x=7.19;lo=2.22;hi=6.65;xa=1.55;xb=5.60
piece('Mint green hallway rear upper wall',(0,wall_y,(hi+8.5)/2),(14.5,.23,8.5-hi),'a0d4b8',G,0)
piece('Mint green hallway rear lower wall',(0,wall_y,lo/2),(14.5,.23,lo),'a0d4b8',G,0)
piece('Mint left rear solid wall to window',( (-7.25+xa)/2,wall_y,(lo+hi)/2),(xa+7.25,.23,hi-lo),'a0d4b8',G,0)
piece('Mint right rear solid window return',((xb+7.25)/2,wall_y,(lo+hi)/2),(7.25-xb,.23,hi-lo),'a0d4b8',G,0)
for x in (-inner_x,inner_x):
 xinner=x-math.copysign(.145,x)
 piece('Mint green hallway side wall',(x,(-13.4+2.92)/2,(8.5+LOW)/2),(.23,16.32,8.5-LOW),'a0d4b8',G,0)
 piece('Pale landing lower hallway wall band',(xinner,(FRONT+2.92)/2,(PAT+1.9)/2),(.065,2.92-FRONT,1.9-PAT),'a9dbbd',G,0)
 # True continuous sloping wall trim follows the full actual staircase.
 vv=[(xinner,FRONT,PAT),(xinner,bottom_start,LOW),(xinner,bottom_start,LOW+1.55),(xinner,FRONT,PAT+1.55)]
 simple_mesh('Physical sloped mint stairwell lower wall band',vv,[(0,1,2,3)],G,mats=('a9dbbd',))
 bx=x-math.copysign(.22,x);a=V((bx,FRONT,PAT+1.17));z=V((bx,bottom_start,LOW+1.17));h=piece('Continuous wooden stair handrail',(a+z)/2,(.15,.16,(z-a).length),'a15e2c',G,.014);h.rotation_euler=(z-a).to_track_quat('Z','Y').to_euler()
 for i in (1,4,7,10):
  yy=FRONT-RUN*i;zz=PAT-RISER*i+1.17;piece('Actual wall handrail mounting bracket',(x-math.copysign(.16,x),yy,zz-.095),(.17,.11,.13),'936232',G,.006)
 piece('Landing wooden horizontal hand rail',(bx,(2.70+FRONT)/2,PAT+1.17),(.15,2.70-FRONT,.16),'a15e2c',G,.012)
piece('Hallway continuous front wall',(0,-13.43,(8.5+LOW)/2),(14.5,.23,8.5-LOW),'a0d4b8',G,.001)
piece('Hallway continuous white ceiling',(0,(-13.4+2.92)/2,8.49),(14.5,16.32,.22),'f3eee4',G,.003)
piece('Large hallway overhead fluorescent panel',(0,-3.75,8.355),(3.25,1.63,.041),'fffefa',G,.011)
for x in (xa+.1,xb-.1,(xa+xb)/2):piece('Hallway window ivory mullion',(x,2.74,(lo+hi)/2),(.16,.29,hi-lo),'f6f1e7',G,.009)
for z in (lo+.09,hi-.09):piece('Hallway window true upper and lower rail',((xa+xb)/2,2.74,z),(xb-xa,.32,.18),'fff9ef',G,.009)
piece('Hallway white stone sill',((xa+xb)/2,2.59,lo-.035),(xb-xa+.24,.60,.15),'f7f0e4',G,.01)
tree=empty('Self built green tree outside school landing window',(3.5,4.45,0),G)
piece('Visible tree trunk',(0,0,2.30),(.36,.48,4.60),'865c39',tree,.025)
ellipse('Rounded green leafy crown',(0,0,5.0),(2.24,1.34,2.38),'6dac67',tree,30,15)
piece('Pale blue sky outside window',(3.2,7.5,4.8),(13,.10,10),'96cced',G,0)
# Hallway PA speaker, green floor marker 2, blue direction sign.
sp=empty('Actual second-floor PA loudspeaker',(-1.68,2.69,6.37),G)
piece('PA ivory square back plate',(0,0,0),(1.39,.16,1.39),'d7d4c5',sp,.025)
for r,dp,c,y in ((.54,.06,'171f27',-.10),(.402,.045,'747b82',-.145),(.145,.038,'1b252b',-.174)):
 o=cyl('Hall speaker dark concentric cone',(0,y,0),r,dp,c,sp,40);o.rotation_euler.x=math.pi/2
for x in (-.54,.54):
 for z in (-.54,.54):o=cyl('PA tiny steel screw',(x,-.102,z),.035,.023,'a5a7a5',sp,16);o.rotation_euler.x=math.pi/2
piece('Green school floor number sign',(-1.68,2.72,5.18),(1.51,.12,1.26),'449d4d',G,.007);word('Floor numeral','2',(-1.68,2.64,5.20),.97,'fffff6',G)
sg=piece('Blue department wayfinding sign',(-7.03,-.20,5.36),(.12,2.65,.67),'2457a9',G,.006)
text=word('Department wayfinding text','MATH DEPT',(-6.957,-.20,5.36),.36,'ffeb52',G);text.rotation_euler.z=math.pi/2
# Approved original teacher, exact role scale. Source phone and physical paper stack held by original stock arm meshes.
Davis,j=load_cast({'Davis':(0,.21,3+PAT)})['Davis'];left=j['Left Arm'];right=j['Right Arm'];left.rotation_mode=right.rotation_mode='QUATERNION'
am=b.data.objects['Davis | Right Arm'];lm=b.data.objects['Davis | Left Arm'];h=b.data.objects['Davis | Head'];lo=min(v.co.z for v in am.data.vertices)
phone=empty('PROP-TCH-PHONE-01 original black phone',(.0,-.16,lo-.067),am)
phone.scale=(.845,.845,1.0);phone['prop_id']='PROP-TCH-PHONE-01';phone['continuity']='Same phone on original right hand until later source drop'
piece('Phone black rounded chassis',(0,0,0),(.65,1.13,.112),'0d0f14',phone,.022)
# Real plane slightly inset/outside chassis, upright texture UV relative hand endcap.
w=.591;h0=1.025;zz=-.059
screen=simple_mesh('Phone authored original incoming caller screen',[(-w/2,h0/2,zz),(w/2,h0/2,zz),(w/2,-h0/2,zz),(-w/2,-h0/2,zz)],[(0,1,2,3)],phone,mats=(tex_material(D/'art/call_incoming.png'),))
u=screen.data.uv_layers.new(name='Original upright phone display mapping')
for i,uv in enumerate(((0,0),(1,0),(1,1),(0,1))):u.data[i].uv=uv
incoming=screen.active_material;connected=tex_material(D/'art/call_connected.png')
piece('Phone thin right side volume rocker',(.332,.12,-.009),(.019,.21,.051),'232831',phone,.003)
pmin=min(v.co.z for v in lm.data.vertices);mn=min(v.co.y for v in lm.data.vertices)
stack=empty('PROP-TCH-PAPERS-01 white worksheets on left stock hand',(0,mn-.092,pmin+.35),lm)
stack['prop_id']='PROP-TCH-PAPERS-01';stack['continuity']='Individual ungraded visible sheets remain until source stairway toss, then actual grade reveal'
for i in range(9):
 q=piece(f'Individual paper stack sheet {i:02d}',(0,.074-i*.022,0),(1.07,.021,1.04),'fdfbf3' if i%2 else 'eeeee6',stack,.003)
 q.rotation_euler.y=math.radians((-1)**i*(i%3)*.40)
# Source sound-wave visual motif recreated as original small shaded circular geometry.
FX=empty('Original hall PA broadcast ring effect');rings=[]
for i in range(4):
 r=empty('Original expanding golden ring',(-1.68,2.46,6.37),FX)
 k=52;pts=[(math.cos(a*math.tau/k),0,math.sin(a*math.tau/k)) for a in range(k)]
 for a,q in zip(pts,pts[1:]+pts[:1]):tube('Actual thin circular broadcast shape',a,q,.022,'cfb345',r)
 rings.append(r)
change=authentic_faces(panel,{'Davis':[(0,1),(629,126)]})
def smooth(u):u=max(0,min(1,u));return u*u*(3-2*u)
def ctr(o):return o.matrix_world@(sum((V(v) for v in o.bound_box),V())/8)
def look(E,P,xy,lens):
 C.location=E;C.data.lens=lens;C.rotation_mode='QUATERNION';q=(P-E).to_track_quat('-Z','Y');v=V(((xy[0]-270)/(lens*30),(480-xy[1])/(lens*30),-1)).normalized();C.rotation_quaternion=q@v.rotation_difference(V((0,0,-1)))
def frame(f):
 S.frame_set(f+1);t=(f-578)/60
 u=smooth((f-630)/9)
 # Original rigid shoulders with natural small asymmetrical reaction and fixed planted feet.
 right.rotation_quaternion=Q((1,0,0),math.radians((-110-63*u)+2.6*math.sin(t*8)*(1-u)))
 left.rotation_quaternion=Q((1,0,0),math.radians(-89+1.1*math.sin(t*3)))
 j['Head'].rotation_euler.z=math.radians(-3+8*smooth((f-590)/26)-8*u);j['Head'].rotation_euler.y=math.radians(2.1*math.sin(t*3)+3*u)
 j['Head'].rotation_euler.x=math.radians(-2+2.4*u);screen.data.materials.clear();screen.data.materials.append(incoming if f<629 else connected)
 change(f);b.context.view_layer.update()
 if f<629:
  k=smooth((f-578)/6);E=V((1.08,-8.85,5.8)).lerp(V((1.62,-5.78,4.79)),k)
  look(E,ctr(h),(246-75*k,420-11*k),34.1+1.5*k)
 else:
  k=smooth((f-629)/10);E=V((.26,-9.12,6.3)).lerp(V((.12,-8.76,6.08)),k)
  look(E,ctr(h),(275,423),30.2)
 for i,r in enumerate(rings):
  active=(f<=586 or f>=628);u=((f-578)*.036+i/4)%1.;v=.55+1.42*u;r.scale=(v,v,v);show(r,active and (f<666 or (f<=668 and u>.5)))
 b.context.view_layer.update()
STATIC=None
def guard(f):
 global STATIC
 parts={k:Solid(b.data.objects['Davis | '+k]) for k in ('Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg')}
 if STATIC is None:STATIC=[Solid(o,ev=True) for o in G.children_recursive if o.type=='MESH' and any(x in o.name.lower() for x in ('wall','floor','landing','step','rail','window','ceiling'))]
 env=[];selfx=[];pr=[];cam=[]
 for k,a in parts.items():
  for c in STATIC:
   if a.overlap(c) and a.tree.overlap(c.tree):env.append([a.name,c.name])
   elif enclosed(a,c):env.append([a.name,c.name,'containment'])
 for a,k in [('Left Arm','Torso'),('Left Arm','Head'),('Right Arm','Torso'),('Right Arm','Head'),('Left Arm','Right Arm')]:
  aa,cc=parts[a],parts[k]
  if aa.overlap(cc) and aa.tree.overlap(cc.tree):selfx.append([a,k,aa.depth(cc),cc.depth(aa)])
 for parent in (phone,stack):
  for ob in parent.children_recursive:
   if ob.type!='MESH' or ob==screen:continue
   a=Solid(ob,ev=True)
   for k,p in parts.items():
    if a.overlap(p) and a.tree.overlap(p.tree):pr.append([ob.name,k,a.depth(p),p.depth(a)])
    elif enclosed(a,p):pr.append([ob.name,k,'containment'])
 for a in STATIC+list(parts.values()):
  if all(bb[0]+.001<C.location[i]<bb[1]-.001 for i,bb in enumerate(a.b)) and inside(a.tree,C.location):cam.append(a.name)
 feet={k:parts[k].b[2][0]-PAT for k in ('Left Leg','Right Leg')}
 return {'f':f,'cross_environment':env,'self_body':selfx,'prop_stock_body':pr,'camera_inside_actual_solid':cam,'sole_gap_to_actual_landing':feet,'phone_on_original':phone.parent.name,'papers_on_original':stack.parent.name,'source_phone_state':'incoming' if f<629 else 'connected'}
frames=range(578,672) if mode in ('full','guard') else [578,583,602,619,628,629,635,643,657,671] if mode!='snap' else [578,602,629,643,671]
rec=[];gg=[]
for f in frames:
 frame(f);rec.append({'f':f,'source_pts':f/60,'camera':list(C.location),'lens':C.data.lens,'phone_actual_screen_xy':list(world_to_camera_view(S,C,screen.matrix_world.translation))})
 if mode=='guard':gg.append(guard(f))
 elif mode=='snap':
  for im in b.data.images:
   if not im.packed_file and im.has_data and im.type not in ('RENDER_RESULT','COMPOSITING'):
    try:im.pack()
    except RuntimeError:pass
  out=O/'snapshots';out.mkdir(exist_ok=True);S.render.filepath='//S04_hall_native.png';b.ops.wm.save_as_mainfile(filepath=str(out/f'S04_Hall_{f:04d}.blend'),compress=True)
 else:
  S.render.filepath=str(N/f'render_{f:04d}.png');b.ops.render.render(write_still=True)
(O/f'hall_{mode}_poses.json').write_text(json.dumps(rec,indent=2))
if mode=='guard':(O/'hall_guard.json').write_text(json.dumps(gg,indent=2))
print('S04 hallway',mode,len(list(frames)),flush=True)
