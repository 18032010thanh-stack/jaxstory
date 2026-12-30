"""SH01 (source f0–61), isolated until exact shot gate. All set pieces locally built."""
from pathlib import Path
from math import *
import sys,json
import bpy as b
from mathutils import Vector as V, Quaternion as Q
from bpy_extras.object_utils import world_to_camera_view
sys.path.insert(0,str(Path(__file__).parent.resolve()))
from sets_and_cast import *
from use_cast_c6 import load_cast,authentic_faces,audit,reg
args=sys.argv[sys.argv.index('--')+1:]
mode=args[0] if args else 'proof'
S,C,panel=init({'Lead':[32,133,99], 'Davis':[82], 'Orange':[77], 'Redhead':[77], 'Brunette':[133], 'LeftStudent':[75]})
# Remove the hidden donor showroom/root proxies altogether; face drivers can otherwise
# revive old 3D decal meshes even though they were hidden in setup. C6 itself is unmodified.
for old in tuple(b.context.scene.objects):
 if old!=C:b.data.objects.remove(old,do_unlink=True)
S.frame_start=1;S.frame_end=62
stl=b.context.preferences.studio_lights.load(str(D/'ClassScreenSoft.sl'),type='STUDIO')
S.display.shading.studio_light=stl.name;S.view_settings.exposure=-.14
S.display.shading.show_shadows=True;S.display.shading.shadow_intensity=.12
S.display.shading.show_cavity=True;S.display.shading.cavity_type='WORLD';S.display.shading.cavity_valley_factor=.58;S.display.shading.cavity_ridge_factor=.12

G=empty('SH01 class set | locally built')
parameters=json.loads((D/'camera_fit_c6b.json').read_text())
HH=parameters['stage']
wood=tex_material(D/'class_visual_f/desktop_oak.jpg')

# Wooden floor courses with small beveled seams, straight classroom walls and ceiling.
floorcolors=('bb814b','bd8d53','b07b49','c08d55','bf844f','b98249','cb975e')
floor_mesh_v=[];floor_mesh_f=[]; floor_mesh_m=[]; uv_xy=[]; palette=[tex_material(D/f'class_visual_f/floor{j}.jpg') for j in range(6)]
for j in range(-20,21):
 for i in range(-9,10):
  x=i*2.35+(1.175 if j%2 else 0);y=j*.735
  k=len(floor_mesh_v);z=.006
  floor_mesh_v.extend([(x-1.172,y-.363,z),(x+1.172,y-.363,z),(x+1.172,y+.363,z),(x-1.172,y+.363,z)])
  floor_mesh_f.append((k,k+1,k+2,k+3));floor_mesh_m.append((i*17+j*11)%len(palette))
flo=simple_mesh('Parquet planks with authored grain',floor_mesh_v,floor_mesh_f,G,mats=palette,ids=floor_mesh_m)
uv=flo.data.uv_layers.new(name='Plank grain')
for fo in flo.data.polygons:
 for i,u in enumerate(fo.loop_indices):uv.data[u].uv=((0,.21),(1,.21),(1,.79),(0,.79))[i]

piece('Subfloor seams',(0,0,-.07),(50,34,.12),'d3b27c',G,0)
def walls():
 piece('Rear classroom neutral wall',(0,7.34,3.87),(23,.21,7.74),'d7ba94',G,0)
 piece('Rear blue wainscot',(0,7.20,1.14),(23,.08,2.28),'5089b2',G,0)
 piece('Rear painted chair rail',(0,7.14,2.32),(23,.08,.109),'fff8e8',G,.003)
 piece('Left classroom wall',(-11.47,0,3.87),(.22,15,7.74),'d7b892',G,0)
 piece('Left blue wainscot',(-11.34,0,1.14),(.08,15,2.28),'548bb4',G,0)
 piece('Left cream rail',(-11.27,0,2.32),(.08,15,.109),'fff9ec',G,0)
 piece('Right classroom wall',(11.47,0,3.87),(.22,15,7.74),'d7b892',G,0)
 # Local roof clearance: a low dropped back edge and an authored shallow sloping ceiling above the dolly.
 # Adjacent classroom walls close the sides; the camera remains under the visible surface. 
 r=[(-11.50,-13.,11.46),(11.50,-13.,11.46),(11.50,7.35,7.74),(-11.50,7.35,7.74)]
 simple_mesh('Continuous interior ceiling soffit',r,[(3,2,1,0)],G,mats=('f3ebe6',))
 for x in (-7.8,-3.88,1.,5.3):
  for y in (4.2,):
   c=piece('Ceiling fluorescent panel',(x,y,7.73+(7.35-y)*.1824),(1.33,2.91,.025),'fffefa',G,.01)
   c.rotation_euler.x=radians(-10.36)
 piece('Math yellow wall sign',(-.52+HH['sign_dx'],7.09,6.47+HH['sign_dz']),(5.50+HH['sign_dw'],.086,.71),'f8d90c',G,.006)
 word('Math motto','MATH = POWER',(-.52+HH['sign_dx'],7.025,6.44+HH['sign_dz']),.59,'201208',G)
walls()
def build_desk(n,x,y,z=0):
 root=empty(n,(x,y,z),G);leg='273343'
 lift=HH['desk_raise']
 piece(n+' pale oak desktop',(0,0,2.03+lift),(3.17,1.51,.13),wood,root,.011,wood=True)
 # no third-party furniture, terms: exact slab, rectangular charcoal metal legs
 for a in (-1,1):
  for c in (-1,1):piece(n+' desk leg',(a*1.463,c*.645,.965+lift/2),(.113,.12,1.93+lift),leg,root,.011)
 return root
def build_seat(n,x,y):
 root=empty(n+' locally modeled chair',(x,y,0),G);leg='303b43'
 lift=HH['lead_raise']
 piece(n+' chair seat',(0,0,.97+lift),(1.66,1.12,.128),'c77732',root,.030)
 piece(n+' backrest',(0,.514,1.57+lift),(1.55,.104,.70),'bf7739',root,.033)
 for a in (-1,1):
  for c in (-1,1):piece(n+' chair leg',(a*.727,c*.439,.46+lift/2),(.107,.107,.92+lift),leg,root,.009)
 return root
def worksheet(pa):
 q=empty('Opening F worksheet',(0.655,-.05,2.105+HH['desk_raise']),pa);q.rotation_euler.z=radians(-5);q.scale=(.855,.855,1)
 piece('F worksheet paper',(0,0,0),(1.08,1.15,.022),'fffdf4',q,.004)
 for j in range(5):piece('worksheet ruled line',(-.02,.25-j*.136,.017),(.89,.012,.004),'b1aca2',q,0)
 word('Worksheet subject','MATH TEST',(0,.435,.015),.12,'202020',q,axis='desk')
 word('Red grade F','F',(.235,-.225,.024),.41,'e62215',q,axis='desk')
 word('Red teacher comment','SEE ME',(.167,-.428,.026),.123,'ca2217',q,axis='desk')
 return q
desk0=build_desk('Lead',HH['desk_shift_x'],-1.25+HH['desk_shift_y']);LCHAIR=build_seat('Lead',.245,.12)
worksheet(desk0)
desk0.location.y+=.22
slab=next(q for q in desk0.children if 'desktop' in q.name)
slab.dimensions.x=3.01;slab.dimensions.y=1.36;slab.location.z+=.13
for leg in desk0.children:
 if 'desk leg' in leg.name:
  leg.location.x=copysign(1.375,leg.location.x)
  leg.location.y=copysign(.585,leg.location.y)
  leg.dimensions.z+=.13;leg.location.z+=.065
 if 'Opening F worksheet' in leg.name:leg.location.z+=.13
for i,(t,col) in enumerate(zip(('ALGEBRA','GEOMETRY','CALCULUS','MATH 2','STATS','TRIG','NUMBERS'),('e5251d','117cdd','1cbd29','ffd91a','a52ad0','f9890c','1fc3cf'))):
 e=empty('Book '+t,(-.835,.055,2.382+HH['desk_raise']+i*.405),desk0)
 e.rotation_euler.z=radians((-4,3,-3,4,-3,0,-2)[i])
 piece('Book hard cover',(0,0,0),(1.07,.87,.377),col,e,.010)
 piece('Book page block',(0,.410,0),(.989,.048,.325),'f4f0de',e,.002)
 word('Textbook title',t,(0,-.450,-.01),.137 if len(t)>=8 else .159,'ffffff',e)
for nm,x,y,col in [
 ('Orange',.71,2.68,'51c637'),('Redhead',1.29,5.00,'f4cb1d'),('Brunette',-1.93,4.28,'37b735'),
 ('LeftStudent',-2.85,1.62,'a830cc'),('Empty Right',4.55,3.84,'dd3826')]:
 dd=build_desk(nm,x,y-1.18);build_seat(nm,x,y+.12)
 piece(nm+' notebook',(0,-.047,2.117+HH['desk_raise']),(.94,.67,.041),col,dd,.012)
 p=piece(nm+' pencil',(-.74,-.22,2.132+HH['desk_raise']),(.04,.36,.045),'f1d015',dd,.006);p.rotation_euler.z=.32

# All position and costumes are specific to original opening, no dummy characters.

roles=load_cast({
 'Lead':(0,0,1.97+HH['lead_raise']),
 'Davis':(3.22+HH['davis_dx']-.44,-.85+HH['davis_dy']+.48,3.0),
 'Orange':(.72,2.94,1.89+HH['lead_raise']-.029),
 'Redhead':(1.19,5.00,1.89+HH['lead_raise']-.29),
 'Brunette':(-2.30,4.28,1.87+HH['lead_raise']),
 'LeftStudent':(-2.85,1.62,1.89+HH['lead_raise'])
})
Lead,jLead=roles['Lead'];Davis,jDavis=roles['Davis'];Orange,jOrange=roles['Orange']
Redhead,jRedhead=roles['Redhead'];Brunette,jBrunette=roles['Brunette'];LSide,jLSide=roles['LeftStudent']

def seat(j,theta=27):
 for part in ('Left Leg','Right Leg'):
  j[part].rotation_euler.x=radians(-theta)
def pose_base():
 for j in (jLead,jOrange,jRedhead,jBrunette,jLSide):seat(j)
 for j in (jLead,jOrange,jRedhead,jBrunette,jLSide):
  j['Left Arm'].rotation_euler.x=radians(-11)
  j['Right Arm'].rotation_euler.x=radians(-11)
 jOrange['Head'].rotation_euler.x=radians(-5)
 jRedhead['Head'].rotation_euler.y=radians(2)
 jBrunette['Head'].rotation_euler.x=radians(-4)
 jLSide['Head'].rotation_euler.z=radians(-35)

pose_base()
# Physical set spacing retake: all identities and camera remain EXACT C6B.
row_shift={'LeftStudent':(-.85,.23), 'Brunette':(-.80,.62),
           'Redhead':(.07,1.07),'Orange':(0,.10),'Lead':(0,0)}
def station(ro,dx,dy):
 r,_=roles[ro]
 r.location.x+=dx;r.location.y+=dy
 for o in G.children:
  if o.name.split('.')[0]==ro or o.name.split('.')[0]==ro+' locally modeled chair':
   o.location.x+=dx;o.location.y+=dy
for ro,(x,y) in row_shift.items():station(ro,x,y)
for ro in ('LeftStudent','Brunette','Orange','Redhead'):
 dd=next(o for o in G.children if o.name.startswith(ro) and not 'chair' in o.name.lower())
 dd.location.y-=.32 if ro!='Redhead' else .18
 if ro=='Orange':dd.location.y+=.30
 slab=next(k for k in dd.children if 'desktop' in k.name)
 slab.dimensions.y=1.29
 for k in dd.children:
  if 'desk leg' in k.name:
   k.location.y=copysign(.535,k.location.y)
   if ro=='Orange' and k.name=='Orange desk leg':k.location.y+=.63
from mathutils.bvhtree import BVHTree
SEAT_SUPPORT={}
jLead['Left Leg'].rotation_euler.x=radians(43)
jLead['Right Leg'].rotation_euler.x=radians(34)
for ro in ('Lead','LeftStudent','Brunette','Orange','Redhead'):
 root,piv=roles[ro]
 if ro=='Redhead':
  root.location.z-=.12
  seat(piv,48)
 ch=next(o for o in G.children if o.name.startswith(ro) and 'chair' in o.name.lower())
 ch.location.x=root.location.x
 ch.location.y=root.location.y+.10
 b.context.view_layer.update()
 pad=next(x for x in ch.children if 'chair seat' in x.name)
 pad.location.y=.42;pad.dimensions.y=.68;pad.dimensions.x=2.24
 b.context.view_layer.update()
 # Sample the true underside of the stock hips/legs over the chair seat.
 # The lowest actual intersection defines safe, almost-touching upholstery.
 trees=[]
 for part in ('Torso','Left Leg','Right Leg'):
  ob=b.data.objects[ro+' | '+part]
  vs=[ob.matrix_world@v.co for v in ob.data.vertices]
  trees.append(BVHTree.FromPolygons(vs,[tuple(p.vertices) for p in ob.data.polygons]))
 def sample_seat():
  b.context.view_layer.update();origin=pad.matrix_world.translation
  depth=[];torso_hits=0
  for ii in range(41):
   x=origin.x-pad.dimensions.x*.499+pad.dimensions.x*.998*ii/40
   for jj in range(21):
    y=origin.y-pad.dimensions.y*.499+pad.dimensions.y*.998*jj/20
    for kk,tree in enumerate(trees):
     co,n,idx,dist=tree.ray_cast(V((x,y,-1)),V((0,0,1)),10)
     if co is not None:
      depth.append(co.z)
      if kk==0:torso_hits+=1
  return depth,torso_hits
 if ro=='Lead':
  # Back-tucked stock legs physically reach under chair. Support actual butt
  # on FRONT underside, never choose the low foot as the chair seat height.
  choices=[]
  pad.dimensions.x=1.88
  for yy,dep in [(-.62,.28),(-.57,.32),(-.5,.35),(-.43,.42),(-.34,.48),(-.29,.54)]:
   pad.location.y=yy;pad.dimensions.y=dep
   zz,hits=sample_seat()
   if zz and hits>=70:choices.append((min(zz),hits,yy,dep,len(zz)))
  assert choices
  opt=max(choices,key=lambda q:(q[0],q[1]))
  touch,hits,py,pdepth,n=opt
  pad.location.y=py;pad.dimensions.y=pdepth
  depths,_=sample_seat()
  print('LEAD real front butt support',opt,flush=True)
 else:
  depths,_=sample_seat()
  assert depths,ro
  touch=min(depths)
 pad.location.z=touch-.064-.004
 for k in ch.children:
  if 'chair leg' in k.name:
   side=copysign(1,k.location.x);rear=k.location.y>0
   if ro=='Lead':
    k.location.x=side*.71
    k.location.y=pad.location.y+copysign(pad.dimensions.y*.37,k.location.y)
   else:
    k.location.x=side*1.065
    k.location.y=.42+(.34 if rear else -.287)
   k.dimensions.z=max(.04,touch-.132)
   k.location.z=(touch-.132)/2
  elif 'backrest' in k.name:k.location.y=.77
 if ro=='Lead':
  # Connect rear back-rest posts to visible chair seat, with clearance outside body.
  for side in (-1,1):
   tube('Chair lower brace',(1.015*side,pad.location.y,touch-.13),(1.015*side,.69,touch-.13),.035,'263547',ch)
   tube('Chair lower brace connector',(.87*side,pad.location.y,touch-.13),(1.015*side,pad.location.y,touch-.13),.035,'263547',ch)
 SEAT_SUPPORT[ro]={'minimum_actual_body_under_surface':touch,'pad_top_world':touch-.004,'contact_gap':.004,
                   'vertical_hit_count':len(depths),'role_base_size':list(root.scale)}
b.context.view_layer.update()
def seat_contact():
 # Graceful asymmetric seated pose, with the right foot clearly supported under the chair.
 jLead['Left Leg'].rotation_euler.x=radians(43)
 jLead['Right Leg'].rotation_euler.x=radians(34)
 b.context.view_layer.update()
 pivot=jLead['Right Leg'].matrix_world.translation
 pad=next(x for x in LCHAIR.children if x.name.startswith('Lead chair seat'))
 assert abs(pad.location.z+.064-SEAT_SUPPORT['Lead']['pad_top_world'])<1e-5
 shoe=b.data.objects['Lead | Right Leg']
 vs=[shoe.matrix_world@v.co for v in shoe.data.vertices]
 lowest=sorted(vs,key=lambda p:p.z)[:3]
 foot=sum(lowest,V())/len(lowest)
 # put rung top at low back corner; edge gap <=0.015 world, verified below
 z=min(v.z for v in vs)
 r=piece('Lead chair anchored foot rail',(foot.x-LCHAIR.location.x,foot.y-LCHAIR.location.y,z-.049),(1.85,.17,.098),'263547',LCHAIR,.006)
 # Connect the rail to fabricated sides, not a floating helper.
 for a in (-1,1):
  tube('Chair lower brace',(a*.725,foot.y-LCHAIR.location.y,z-.047),
       (a*.725,-.439,z-.047),.04,'263547',LCHAIR)
 b.context.view_layer.update()
 return {'seat_gap':SEAT_SUPPORT['Lead']['contact_gap'], 'all_actual_body_support':SEAT_SUPPORT,
         'right_foot_support_gap':abs(z-(r.matrix_world.translation.z+.049)),
         'right_foot_floor_min_z':z,'owner':'Lead hips on own orange chair; right foot on own chair rail',
         'pivot_role':'Right Leg; original R6', 'chair_anim':'static'}
CONTACT=seat_contact()
# Harmless symbol in the cartoon source: short stylized yellow flame silhouette above the Lead.
fl=empty('Roasted student · dry visual metaphor',(.048,-.108,2.005),jLead['Head'])
for i,(x,y,z,ww,dd,hh,c,ry) in enumerate([
 (-.091,.00,0,.181,.18,.57,'ffff05',-6),(.14,.06,-.135,.17,.15,.42,'ffbe0a',9),
 (.031,-.045,-.06,.135,.125,.54,'fff525',7)]):
 o=ellipse('Cartoon flame lobe',(x,y,z),(ww,dd,hh),c,fl);o.rotation_euler.y=radians(ry)
smoke=[ellipse('Stylized explanatory puff',(0,0,0),(1,.10,1),'b79880',G) for _ in range(4)]
face.tracks={n:[(0,i)] for n,i in {'Lead':32,'Davis':82,'Orange':77,'Redhead':77,'Brunette':133,'LeftStudent':75}.items()}
face.tracks['Lead']=[(0,32),(38,133)]
change=authentic_faces(panel,face.tracks)

def lerp(a,b,u):return a+(b-a)*u
def mix(a,b,u):return V(tuple(lerp(x,y,u) for x,y in zip(a,b)))
def smooth(x):x=max(0,min(1,x));return x*x*(3-2*x)
ARM={0:(393,493),1:(401,485),8:(393,480),16:(388,477),38:(384,475),61:(384,475)}
def wrist_target(sf):
 ks=sorted(ARM)
 if sf in ARM:return ARM[sf]
 a=max(x for x in ks if x<sf);b1=min(x for x in ks if x>sf)
 u=smooth((sf-a)/(b1-a));return tuple(lerp(x,y,u) for x,y in zip(ARM[a],ARM[b1]))
def aim_palm(j,pt):
 # Physically original rigid R6 rotation: mobile crease neither lengthens nor adds a joint.
 world=j.matrix_world
 origin=world.translation;hand=V((-.5,-.50,-1.26));ww=world@hand
 f=960*C.data.lens/32;xp,yp=pt; xp-=43
 d=C.rotation_quaternion@V(((xp-270)/f,(480-yp)/f,-1)).normalized()
 cp=C.location; center=(origin-cp).dot(d);ra=(ww-origin).length
 dis=abs((cp+d*center-origin).length)
 if dis<ra:
  m=sqrt(max(0,ra*ra-dis*dis))
  picks=[cp+d*(center-m),cp+d*(center+m)]
  # Source cues show teacher's assertive arm extends away from camera; lock same far branch
  # across the whole shot. Nearest-choice toggled solutions at frame ~9 in W05.
  t=picks[0]
 else:t=cp+d*center
 local=world.inverted()@t
 if local.length>.1:
  rot=hand.normalized().rotation_difference(local.normalized())
  q=j.rotation_euler.to_quaternion()@rot
  twist=radians(13)
  q=q @ Q(hand.normalized(),twist)
  j.rotation_mode='QUATERNION';j.rotation_quaternion=q
FRAME=[0]
def cue(f):
 FRAME[0]=int(f)
 sf=max(0,min(61,int(f)));u=smooth((sf-1)/38)
 aa=list(map(int,parameters['fit'].keys()))
 if sf in aa:
  d=parameters['fit'][str(sf)]; C.location=V(d['loc']);C.rotation_mode='QUATERNION';C.rotation_quaternion=Q(d['quat']);C.data.lens=d['lens']
 else:
  l=max(q for q in aa if q<sf);r=min(q for q in aa if q>sf)
  d,e=parameters['fit'][str(l)],parameters['fit'][str(r)]
  z=(sf-l)/(r-l)
  # unsmoothed microcut f0→1 never interpolates; motion elsewhere eases at the endpoints
  z=(1-(1-z)**5.65) if l==1 else .15*z+.85*smooth(z)
  C.location=mix(d['loc'],e['loc'],z);C.rotation_mode='QUATERNION'
  C.rotation_quaternion=Q(d['quat']).slerp(Q(e['quat']),z);C.data.lens=lerp(d['lens'],e['lens'],z)
 jLead['Head'].rotation_euler.z=radians(lerp(4,1,smooth((sf-10)/30)))
 jLead['Head'].rotation_euler.x=radians(lerp(-9,-18,smooth((sf-8)/29)))
 Davis.rotation_euler.z=radians(-29 if sf==0 else lerp(-29,-22,u))
 jDavis['Head'].rotation_euler.z=radians(lerp(-11,-12,u))
 jDavis['Head'].rotation_euler.y=radians(lerp(-3,-8,u))
 jDavis['Left Arm'].rotation_mode='XYZ'; jDavis['Left Arm'].rotation_euler=(radians(9),radians(112 - 5*u),radians(-3))
 jDavis['Right Arm'].rotation_euler=(radians(-5),radians(-5),0)
 # Held frown is the reaction punchline; no wiggle loop on the body.
 fl.scale=V((1.12+.045*sin(sf*.42),1.06,1.22+.061*sin(sf*.62)))
 # Subtle directional geometry, color near the source smoke on tan wall.
 for k,pf in enumerate(smoke):
  v=((sf+k*14)%53)/53
  pf.location=(-.25+k*.20+sin(sf*.047+k)*.16,.43+k*.085,4.96+k*.25+v*.47)
  rr=.056+.18*v+(k==0)*.08;pf.scale=(rr,.12,rr);pf.hide_render=True
 change(sf)
 b.context.view_layer.update()
 # Current source-proven shot camera lower and closer from actual T3 trial;
 # preserve actor rig, physically look toward the approved head rather than resize.
 p=jLead['Head'].matrix_world@V((0,-.59,.5))
 a=world_to_camera_view(S,C,p)
 w=.43+.57*smooth(sf/15)
 dst=V((a.x*540,(1-a.y)*960-12*smooth(sf/16),0))
 C.location+=V((0,1.00*w,-1.03*w));C.data.lens*=1+.070*w
 base=(p-C.location).to_track_quat('-Z','Y');d=V(((dst.x-270)/(C.data.lens*30),(480-dst.y)/(C.data.lens*30),-1)).normalized()
 C.rotation_quaternion=base @ d.rotation_difference(V((0,0,-1)))
 b.context.view_layer.update()
 # Level actual rear sign to observed source line; recenter same lead-face anchor.
 sign=b.data.objects['Math yellow wall sign'];x=max(v.co.x for v in sign.data.vertices);z=max(v.co.z for v in sign.data.vertices)
 w0=sign.matrix_world@V((-x,0,z));w1=sign.matrix_world@V((x,0,z))
 goal=radians(-1.1+1.53*smooth(sf/18))
 for _ in range(4):
  v0=world_to_camera_view(S,C,w0);v1=world_to_camera_view(S,C,w1)
  theta=atan2(-(v1.y-v0.y)*960,(v1.x-v0.x)*540)
  C.rotation_quaternion=C.rotation_quaternion @ Q(V((0,0,1)),goal-theta)
  b.context.view_layer.update()
  current=C.rotation_quaternion.inverted()@(p-C.location).normalized()
  C.rotation_quaternion=C.rotation_quaternion @ d.rotation_difference(current)
  b.context.view_layer.update()
 aim_palm(jDavis['Left Arm'],wrist_target(sf)); b.context.view_layer.update()
def project(o,w):
 p=world_to_camera_view(S,C,o.matrix_world@V(w));return (round(p.x,4),round(1-p.y,4))
O=D/('opening_sh01_c6j' if mode in ('proof','whole_shot','save') else 'opening_sh01_c6j_snaps' if mode=='snapshot' else 'opening_sh01_c6j_measure'); O.mkdir(exist_ok=True)
frames=[int(x) for x in args[1:]] or (list(range(62)) if mode in ('whole_shot','guard') else [0,1,16,38,61])
metrics=[];world={}
from sh01_solid_guard import Guard
solid_guard=Guard(roles,G,CONTACT) if mode in ('whole_shot','guard') else None
def point(o,p):return list(o.matrix_world@V(p))
# Face geometry is authoritative and fixed. Measure exact evaluated projection envelope,
# source comparison separate from merely validating technically loaded files.
def projected_bounds(ob):
 px=[world_to_camera_view(S,C,ob.matrix_world@v.co) for v in ob.data.vertices]
 return [min(q.x for q in px),min(1-q.y for q in px),max(q.x for q in px),max(1-q.y for q in px)]

for f in frames:
 S.frame_set(f+1);cue(f)
 metrics.append({'source_frame':f,'time':f/60,
  'lead_face':project(jLead['Head'],(0,-.59,.5)),'teacher_face':project(jDavis['Head'],(0,-.59,.5)),
  'desk_top_fl':project(desk0,(-1.586,-.755,2.09+HH['desk_raise'])),'desk_top_fr':project(desk0,(1.586,-.755,2.09+HH['desk_raise'])),
  'shirt_led':project(jDavis['Torso'],(-.654,-.645,-.37)),
  'actor_sizes':[round(Lead.scale.x,4),round(Davis.scale.x,4)],
  'lead_head_bounds':projected_bounds(b.data.objects['Lead | Head']), 'davis_head_bounds':projected_bounds(b.data.objects['Davis | Head']), 'misc':{k:next(i for a,i in reversed(v) if a<=f) for k,v in face.tracks.items()}})
 world[str(f)]={'cam_loc':list(C.location),'cam_rotvec_quat':list(C.rotation_quaternion),'lens':C.data.lens,
  'lead_eye':point(jLead['Head'],(0,-.59,.63)),
  'lead_chin':point(jLead['Head'],(0,-.49,.04)),
  'lead_head_left':point(jLead['Head'],(-.587,-.17,.49)),
  'lead_head_right':point(jLead['Head'],(.587,-.17,.49)),
  'davis_eye':point(jDavis['Head'],(0,-.59,.63)),
  'davis_chin':point(jDavis['Head'],(0,-.49,.04)),
  'davis_led':point(jDavis['Torso'],(-.654,-.645,-.37)),
  'davis_shoe':point(Davis,(0,-.55,-2.93)),
  'davis_arm_pivot':point(jDavis['Left Arm'],(0,0,0)),
  'davis_fist':point(jDavis['Left Arm'],(-.5,-.52,-1.28)),
  'desk_fr':point(desk0,(1.585,-.755,2.10+HH['desk_raise'])),'desk_br':point(desk0,(1.585,.755,2.10+HH['desk_raise'])),
  'desk_foot':point(desk0,(1.464,-.646,.02)),
  'sign_l':[-3.27,7.02,6.47],'sign_r':[2.23,7.02,6.47],
  'rear_rail':[-.4,7.15,2.33]}
 if solid_guard:solid_guard.frame(f)
 if mode=='snapshot':
  for im in b.data.images:
   if not im.packed_file and im.has_data and im.type not in ('RENDER_RESULT','COMPOSITING'):
    try: im.pack()
    except RuntimeError: pass
  S.render.filepath='//SH01_native.png'
  b.ops.wm.save_as_mainfile(filepath=str(O/f'SH01_Exact_{f:04d}.blend'),compress=True)
 if mode in ('proof','whole_shot'):
  S.render.filepath=str(O/f'render_{f:04d}.png');b.ops.render.render(write_still=True)
if solid_guard:solid_guard.save(O/'actual_solid_geometry_guard.json')
(O/'chair_contact.json').write_text(json.dumps(CONTACT,indent=2))
(O/'worldpoints.json').write_text(json.dumps(world,indent=2))
(O/'projection.json').write_text(json.dumps(metrics,indent=2))
if mode=='save':
 for im in b.data.images:
  if im.source=='FILE' and not im.packed_file:im.pack()
 b.ops.wm.save_as_mainfile(filepath=str(O/'SH01_opening_w01.blend'),compress=True)
print('SHOT01 exact staged frame IDs',frames)
