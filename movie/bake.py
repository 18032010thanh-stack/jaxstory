import os,sys,numpy as np,subprocess,pickle
from pathlib import Path
from math import *
assert os.getenv('GITHUB_ACTIONS')=='true'
sys.path.insert(0,str(Path('stills').resolve()))
sys.path.insert(0,str(Path('movie').resolve()))
import episode as e
import blocking as path
import bpy
from mathutils import Vector as V,Matrix as M,Quaternion
actors={};bubbles=[];original=e.actor;gum=e.gum
def cast(name,*args,**kwargs):
 def capture(*a):
  body=importer(*a);actors[name]=body;return body
 importer=e.rig.import_avatar;e.rig.import_avatar=capture
 try:return original(name,*args,**kwargs)
 finally:e.rig.import_avatar=importer
def bubble(p,r,*args):
 before=set(bpy.data.objects);gum(p,r,*args)
 bubbles.append((V(p),[(x,x.matrix_world.copy()) for x in set(bpy.data.objects)-before]))
def noop(*a):pass
e.portraits()
subprocess.run(['python3','stills/screens.py'],check=True)
e.dual(626)
subprocess.run(['python3','stills/laptop.py'],check=True)
e.actor=cast;e.gum=bubble;e.snapshot=noop
def mesh(ob,dg):
 me=ob.evaluated_get(dg).data;me.calc_loop_triangles()
 vi=np.array([v.co[:] for v in me.vertices],np.float32)
 ix=np.array([l.vertex_index for l in me.loops])
 normals=np.array([n.vector[:] for n in me.corner_normals],np.float32)
 uv=np.zeros((len(ix),2),'f')
 if me.uv_layers.active:me.uv_layers.active.data.foreach_get('uv',uv.reshape(-1))
 tri=np.array([t.loops[:] for t in me.loop_triangles]).flatten()
 mat=me.materials[0];nodes=mat.node_tree.nodes
 tex=next((n for n in nodes if n.type=='TEX_IMAGE'),None)
 mix=next((n for n in nodes if n.type=='MIX'),None)
 bs=nodes.get('Principled BSDF')
 color=(mix.inputs[6].default_value[:3] if mix else bs.inputs['Base Color'].default_value[:3] if bs and not tex else (1,1,1))
 attr=[*np.power(color,1/2.2),bs.inputs['Roughness'].default_value if bs else -1,bs.inputs['Emission Strength'].default_value if bs else 0]
 data=np.column_stack([vi[ix],normals,uv,np.tile(attr,(len(ix),1))])[tri].astype('f')
 return data,tex
def clamp(x):return max(0,min(1,x))
def E(a,b):
 x=clamp((t-a)/(b-a));return x*x*(3-2*x)
def B(a,d=.13):
 x=max(0,(t-a)/d);return 1-exp(-4*x)*cos(6*x)
def pulse(a,d=.3):return sin(pi*clamp((t-a)/d))
def face(name,f):
 if name in actors:faces[actors[name]['parts']['Head']]='input/faces/JCS_'+f+'.png'
def pose(w,h=0,n=0,z=0,l=0,r=0,x=0,y=0,roll=0,yaw=0):
 if w not in actors:return
 a=actors[w];rt=a['root'];j=a['joints']
 rt.location+=V((x,y,z));rt.rotation_euler.z+=radians(yaw)
 j['Head'].rotation_euler.z+=radians(h);j['Head'].rotation_euler.x-=radians(n)
 j['Torso'].rotation_euler.y-=radians(roll)
 j['Right Arm'].rotation_euler.x+=radians(l);j['Left Arm'].rotation_euler.x+=radians(r)
def walk(name,route,backward=False,settle=.24):
 a=actors[name];root=a['root'];j=a['joints']
 u=route.progress(t)
 start=V(route.origin);delta=V(route.destination)-start
 fraction=route.distance_fraction(u)
 position=start+delta*fraction
 root.location.xy=position
 walk_yaw=atan2(-delta.x,delta.y)+(pi if backward else 0)
 turn=atan2(sin(walk_yaw-root.rotation_euler.z),cos(walk_yaw-root.rotation_euler.z))
 weight=(1-E(route.end,route.end+settle))*E(route.start-.18,route.start+.04)
 root.rotation_euler.z+=turn*weight
 if not 0<u<1:return
 scale=root.scale.x
 for side in ('Right','Left'):
  foot=0
  lift=0
  placements=list(route.placements(side))
  for (phase,placed),(landing,destination) in zip(placements,placements[1:]):
   if u>=landing:
    foot=destination
    continue
   swing=clamp((u-phase-(landing-phase)*.41)/((landing-phase)*.59))
   foot=placed+(destination-placed)*swing*swing*(3-2*swing)
   lift=route.swing*sin(pi*swing)
   break
  direction=-1 if backward else 1
  reach=(foot-fraction)*delta.length*direction/(2*scale)
  bend=asin(min(.88,max(-.88,reach)))
  joint=j[side+' Leg']
  joint.rotation_euler.x=bend
  joint.location.z+=lift
  j[side+' Arm'].rotation_euler.x-=bend*radians(route.arms)/.45
def showphone(key):faces[bpy.data.objects['Display']]='out/'+key+'.png'
def scalegum(k,f,offset=(0,0,0)):
 p,obs=bubbles[k]
 for ob,m in obs:
  ob.matrix_world=M.Translation(p+V(offset))@M.Scale(max(.001,f),4)@M.Translation(-p)@base[ob]
def follow_mouth(name, index, radius, size, shift=0):
 head=actors[name]['parts']['Head']
 bpy.context.view_layer.update()
 center=head.matrix_world@V((0,.58,-.216))
 forward=head.matrix_world.to_3x3()@V((0,1,0))
 center+=forward.normalized()*(radius*size*.81)+V((shift,0,-.029))
 scalegum(index,size,center-bubbles[index][0])

def reaction(start, attack=.16, hold=.22, release=.42):
 return E(start,start+attack)*(1-E(start+attack+hold,start+attack+hold+release))

def track_camera(i, shot_start):
 global bank
 # Move the eye and the point of interest separately to preserve real parallax.
 local=t-shot_start
 slide=.63*(1-exp(-2.7*local))+.14*local
 direction=-1 if int(shot_start*2)%2 else 1
 if i in (235,544,626):
  return
 eye.x+=slide*direction
 eye.z+=.26*(1-exp(-2*local))-.052*local
 eye.y+=.40*(1-exp(-2.0*local))+.093*local
 target.x+=.105*direction*sin(local*1.15)
 target.z+=.09*sin(local*.95)
 bank+=1.65*direction*(1-exp(-1.8*local))
def point_arm(name, arm, goal, reach, grip=False):
 joint=actors[name]['joints'][arm+' Arm']
 bpy.context.view_layer.update()
 direction=goal-joint.matrix_world.translation
 if direction.length<.01:return joint.matrix_world.translation
 world=direction.to_track_quat('-Z','Y')
 local=joint.parent.matrix_world.to_quaternion().inverted()@world
 joint.rotation_euler=joint.rotation_euler.to_quaternion().slerp(local,reach).to_euler(joint.rotation_mode)
 bpy.context.view_layer.update()
 length=min(1.54,max(.97,direction.length)) if grip else 1.48
 return joint.matrix_world@V((0,0,-length))

def grip_phone(name, arm, side, depth=.015):
 phone=bpy.data.objects['Phone']
 bpy.context.view_layer.update()
 edge=phone.matrix_world.to_3x3()@V((side*.48,depth,-.07))
 wrist=point_arm(name,arm,phone.location+edge,1)
 phone.location=wrist-edge

def opening_phone():
 phone=bpy.data.objects['Phone']
 if t<=.44:
  phone.location=actors['jax']['root'].location+V((1.04,-.86,3.18))
  grip_phone('jax','Right',-1)
  opening_phone.release=phone.location.copy()
 else:
  flight=E(.44,1.08)
  phone.location=opening_phone.release.lerp(V((.015,-1.27,.109)),flight)
  phone.location.z+=.59*sin(pi*flight)+.13*pulse(1.08,.23)

def pickup_phone():
 phone=bpy.data.objects['Phone']
 if t<4.38:return
 # Resolve the grip relative to the phone edge. Once grabbed the prop uses
 # the arm's solved wrist, including reach limits and the character's rise.
 offset=phone.matrix_world.to_3x3()@V((.47,.01,-.09))
 goal=phone.location+offset
 reach=E(4.38,4.52)
 mia=actors['mia']
 shoulder=mia['joints']['Right Arm'].matrix_world.translation
 direction=goal-shoulder
 if direction.length>1.48:
  grounded=direction.copy();grounded.z=0
  mia['root'].location+=grounded.normalized()*min(.83,(direction.length-1.48)*1.28)*reach
 wrist=point_arm('mia','Right',goal,reach,grip=True)
 if t>=4.52:phone.location=wrist-offset

def press_phone():
 arm_in=E(12.66,13.21)*(1-E(13.31,13.77))
 finger=touch_finger
 finger.hide_render=arm_in<.03
 if finger.hide_render:return
 phone=bpy.data.objects['Phone']
 tap=phone.matrix_world@V((.18,-.104,.354))
 # The finger extends from the near corner of the R6 hand toward the glass.
 approach=V((.38,-.44,-.07))*(1-arm_in)+V((.028,-.035,0))
 tip=tap+approach
 bend=V((.24,-.065,-.18))
 wrist=point_arm('mia','Right',tip+bend,arm_in)
 direction=tip-wrist
 if direction.length>.61:
  tip=wrist+direction.normalized()*.61
 finger.location=wrist.lerp(tip,.5)
 finger.rotation_euler=(tip-wrist).to_track_quat('Z','Y').to_euler()
 finger.scale.z=max(.055,(tip-wrist).length/.58)
def shot(x,y,z,height,dist=10,dx=0,dz=.65,roll=0):
 global eye,target,H,bank
 eye=V((x+dx,y-dist,z+dz));target=V((x,y,z));H=height;bank=roll
def move(i):
 global H,eye,target,bank
 cam=e.S.camera;eye=cam.location.copy();target=eye+cam.matrix_world.to_quaternion()@V((0,0,-10))
 H=10*cam.data.sensor_height/cam.data.lens;bank=0
 p=bpy.data.objects.get('Phone')
 for k,name in enumerate(actors):
  pose(name,3*sin(t*4+k),2*sin(t*5+2*k),.035*sin(t*6+k),4*sin(t*5+k),4*cos(t*6+k),roll=1.4*sin(t*4+k))
 if i==1:
  f=E(.45,1.08);hit=pulse(.44,.45);fall=E(.48,1.10)
  walk('jax',path.OPENING,settle=.39)
  walk('kai',path.KAI_INTERCEPTS,settle=.27)
  pose('kai',-16,13,0,-55+82*B(.35,.21)-55*B(.76),25,y=-.19*pulse(.34,.49))
  pose('jax',-12,12*f,-1.47*fall,47*hit,-32*f,x=-.58*pulse(.44,.63)+.17*fall,roll=-23*hit)
  actors['jax']['joints']['Torso'].rotation_euler.x+=radians(-24*hit)
  if t>=.44:
   for leg in ('Left Leg','Right Leg'):
    actors['jax']['joints'][leg].rotation_euler.x=1.55*fall+(.22 if leg=='Left Leg' else -.19)*hit
  p.location=V((-1.22,-.89,3.57)).lerp(V((.015,-1.27,.109)),f)
  p.location.z+=.59*sin(pi*f)+.13*pulse(1.08,.23)
  p.rotation_euler.x=radians(-89*f)
  p.rotation_euler.y=radians(358*f)
  p.rotation_euler.z=radians(10-2*f)
  if t>.73:face('jax','stung')
  if t<.3:face('jax','smirk')
  laugh1=reaction(1.40,.12,.34,.29)
  laugh2=reaction(1.64,.13,.33,.34)
  pose('kai',-17*laugh1,-19*laugh1+9*sin(27*t)*laugh1,0,36*laugh1,13*laugh1,roll=10*laugh1)
  pose('red',16*laugh2,-13*laugh2+10*sin(28*t)*laugh2,0,25*laugh2,38*laugh2,roll=-9*laugh2)
  face('kai','laugh' if 1.40<t<2.18 else 'smirk')
  face('red','laugh' if 1.64<t<2.47 else 'sideeye')
  if t<1.4:
   shot(-2.31+1.25*path.OPENING.progress(t),-.10,2.56-.28*fall,10.5+.71*hit,11,
        dx=-1.87+2.56*fall,dz=1.21+.42*fall,roll=-3*hit)
  elif t<2.64:
   shot(.64,1,4.38,5.1-.47*(t-1.4),12,dz=-2)
   pose('red',0,-6,0,-30,11)
  else:shot(-1.52,0,2.85,4.39-.55*(t-2.64),8,dz=1.5)
 elif i==2:
  reach=E(3.65,4.28)
  rise=E(4.52,5.09)
  crouch=E(4.09,4.49)*(1-rise)
  phone_rise=E(4.52,5.21)
  p.location=(.015+.14*E(5.15,5.61),-1.27, .109+2.32*phone_rise)
  p.rotation_euler.x=radians(-89+82*phone_rise)
  p.rotation_euler.y=radians(12*phone_rise)
  p.rotation_euler.z=radians(8-8*phone_rise)
  walk('mia',path.MIA_ENTERS,settle=.26)
  pose('mia',-18*reach,32*crouch,0,0,7*rise,x=.10*rise,y=-.08*reach,roll=-4*crouch)
  joints=actors['mia']['joints']
  joints['Torso'].rotation_euler.x+=radians(67*crouch)
  if crouch:
   parent_rotation=joints['Torso'].rotation_euler.to_quaternion()
   for side,angle in [('Left',-87),('Right',84)]:
    joint=joints[side+' Leg']
    grounded=parent_rotation.inverted()@Quaternion((1,0,0),radians(angle*crouch))
    joint.rotation_euler=joint.rotation_euler.to_quaternion().slerp(grounded,crouch).to_euler(joint.rotation_mode)
  pose('jax',-22+29*rise,22-26*rise,0,0,13*rise)
  face('mia','worried' if t<4.16 else 'focused' if t<4.94 else 'relieved')
  if t>5.06:
   face('jax','alert' if t<5.42 else 'embarrassed' if t<5.93 else 'relieved')
   for ob in actors['jax']['parts']['Head'].children:
    if ob.name.startswith('Bead'):ob.hide_render=True
  if t<5.81:
   shot(.25,-.6,2.51+.39*rise,8.95-.78*reach,9.8,dx=-1.24+.38*rise,dz=1.8-.32*rise)
  else:shot(-1.16,-.24,3.07,5.12,8,dx=.66)
 elif i==3:
  up=B(7.31,.4)
  walk('jax',path.JAX_TO_COUNTER)
  walk('mia',path.MIA_TO_COUNTER)
  p.location.z-=1.79*(1-up);p.rotation_euler.y+=.24*(1-up)
  pose('mia',10,8*(1-up),.22*pulse(7.25),-76*(1-up),90*pulse(8.35,.7))
  face('jax','worried' if t<7.38 else 'surprise' if t<8.46 else 'focused')
  face('mia','smirk' if t<7.31 else 'surprise' if 7.65<t<8.15 else 'relieved')
  if t<7.63:
   shot(-.29,-.47,2.88,15.40-3.84*E(6.55,7.63),11,dx=-2.18+1.17*E(6.55,7.63),dz=1.48)
  elif t>8.04:shot(-.37,-1.3,4.18,4.04-.38*(t-8.04),8)
 elif i==4:
  jump=pulse(15.24,.53)+.66*pulse(15.84,.43)
  pose('jax',20-24*E(10.1,10.4),12*sin(t*6)+14-24*jump,jump*.83,-101+96*B(15.21,.34),-112+108*B(15.21,.34))
  pose('mia',-10,13,0,17*pulse(13.03,.34),46*jump)
  walk('mia',path.MIA_TO_BUTTON,settle=.31)
  if t<13.23:showphone('Jax0')
  if 12.53<t<13.91:
   showphone('subdone' if t>=13.23 else 'sub')
   ready=E(12.54,12.88)*(1-E(13.42,13.94))
   pose('mia',-17*ready,13*ready,0,0,0,y=-.18*ready)
   p.rotation_euler.y*=.28
  face('jax','alert' if t<10.3 else 'stung' if t<11.62 else 'embarrassed' if t<13.21 else 'surprise' if t<14.82 else 'laugh' if t<15.79 else 'relieved')
  face('mia','worried' if t<11.81 else 'smirk' if t<13.23 else 'relieved' if t<14.98 else 'laugh')
  if t<10.45:shot(-.89,0,4.47,3.94-.56*(t-9.55))
  elif t<11.87:shot(-.36,-.78,4.05,5.49)
  elif t<12.6:shot(.48,-.47,3.29,8.68,9,dx=1.18-.8*E(11.87,12.6));face('mia','smirk')
  elif t<14.53:shot(.34,-1.76,4.02,4.74-.29*B(13.22,.28),8,dx=.41,dz=.63)
  elif t<15.3:shot(-.91,0,4.6,3.82)
  else:shot(-.1,-.6,4.6,9.33)
 elif i==235:
  if t<17.96:
   drift=E(16.24,17.96)
   shot(.06,-.67,3.83,11.30-.58*drift,11.3,dx=-1.95+1.4*drift,dz=1.25-.58*drift,roll=-1.75)
  else:
   drift=E(17.96,19.4)
   shot(-.09,-.23,3.8,10.50+.30*drift,10.3,dx=1.65-.94*drift,dz=.30+.25*drift,roll=1.4-2*drift)
  for k,name in enumerate(('jax','mia')):
   ready=reaction(16.28+.20*k,.22,.18,.53)
   strain=reaction(18.09+.27*k,.32,.43,.40)
   size=(1.00+.15*k)*E(16.87+.21*k,17.71+.09*k)+(1.24-.37*k)*E(17.94+.14*k,19.33)
   size*=1+.047*sin(20*t+2*k)
   look=1 if k==0 else -1
   glance=reaction(17.51+.19*k,.14,.28,.23)
   pose(name,look*(22*glance+8*ready),-10*ready+11*strain,.12*ready,
        37*ready+23*strain,24*ready+18*strain,roll=look*(9*ready+9*strain-8*glance))
   face(name,('smirk' if k==0 else 'sideeye') if t<16.81 else 'focused' if t<18.01 else 'effort' if k==0 else 'alert')
   follow_mouth(name,k,.338 if k==0 else .416,size)
 elif i==544:
  shock=reaction(19.4,.085,.29,.48)
  sticky=reaction(20.10,.31,.30,.44)
  tilt=reaction(19.66,.22,.13,.47)
  drift=E(19.4,21.08)
  shot(.07,-.32,3.9,10.28-.58*drift+.53*pulse(19.4,.24),10.8,
       dx=-1.55+.78*drift,dz=.65+.39*drift,roll=-3*pulse(19.4,.25))
  pose('jax',-11*shock+18*sticky,-18*shock+23*sticky,.16*pulse(19.4,.3),
       29*shock-71*sticky,24*shock-15*sticky,roll=-10*shock+8*sticky)
  pose('mia',-24*tilt,10*tilt-14*shock,.12*sin((t-19.4)*22)*tilt,
       -36*(1-shock)+33*tilt,-45*(1-shock)+17*tilt,roll=12*shock-10*tilt)
  face('jax','alert' if t<19.77 else 'embarrassed' if t<20.29 else 'effort')
  face('mia','alert' if t<19.72 else 'laugh' if t<20.45 else 'relieved')
  for ob in pieces:
   dt=t-19.4
   ob.location.x+=(ob.location.x+1.67)*dt*2.55
   ob.location.z+=.60*dt-3.9*dt**2
  # Keep residue on the face as Jax recoils and tries to pull it off.
  for ob in gum_residue:
   ob.matrix_world=actors['jax']['parts']['Head'].matrix_world@residue_local[ob]
 elif i==626:
  v=E(21.48,22.72);rush=E(22.70,23.49);drift=E(21.08,22.71)
  shot(-.02,-.19,3.81,10.90-.55*drift-3.65*rush,11.15-1.62*rush,
       dx=1.57-1.46*drift,dz=.92-.33*drift,roll=1.8*(1-drift))
  prepare=reaction(21.12,.18,.15,.3)
  face('jax','focused' if t<21.58 else 'effort' if t<22.25 else 'surprise' if t<22.56 else 'alert')
  face('mia','smirk' if t<21.62 else 'worried' if t<22.13 else 'surprise' if t<22.62 else 'alert')
  pose('mia',-11-15*v,-8*prepare-15*v,.18*reaction(22.49),-64*(1-v),-91*(1-v),x=.20*v,roll=-12*v)
  pose('jax',13*prepare,15*prepare-8*v,0,-80*(1-v),-45*(1-v),roll=10*v-10*prepare)
  size=.035+.965*v+2.62*rush
  scalegum(0,size,(-1.29*(1-v)-.18*rush,2.50*(1-v)-2.65*rush,1.01*(1-v)+.66*rush))
  for ob in tube:ob.hide_render=v<.52 or rush>.21
 elif i in (655,691):
  H=10.34
  if i==655:
   pose('jax',0,14*pulse(24.31,.39),0,0,18*pulse(24.33,.31))
   if t>24.61:faces[bpy.data.objects['Display']]='out/completed.png'
   if t>24.15:shot(-.43,-1.36,4.02,7.42-.45*B(24.62,.35),dz=.7)
  else:
   pose('jax',-21+21*E(25.38,25.72),-9,.42*pulse(26.04,.52),13*B(25.55,.3),-73+78*B(25.54,.3))
   face('jax','alert' if t<25.58 else 'relieved' if t<25.9 else 'laugh')
   if t>26.09:shot(1.99,-3.95,4.58,4.44)
 elif i==8:
  up=B(29.36,.35);reveal=B(32.56,.32)
  p.location.y=-2.79; p.location.z-=5.02*(1-up)
  if t<32.55:showphone('load'+str(min(99,int(100*E(29.58,31.34)))))
  pose('jax',15*sin(t*4)*(1-up),6*up,0,-58*(1-up),-58*(1-up))
  for k,name in enumerate(['kai','red']):
   pose(name,0,9*(1-reveal),(.93+.09*sin(t*18))*(1-reveal),-40+60*reveal,18*reveal,roll=(-1)**k*6*pulse(32.6,.4))
   stagger=.15*k
   face(name,'smirk' if t<27.30+stagger else 'laugh' if t<28.41+stagger else 'sideeye' if t<32.53+stagger else 'alert' if t<34.0+stagger else 'worried')
   walk(name,path.KAI_BACKS_OFF if k==0 else path.RED_BACKS_OFF,backward=True)
  face('jax','focused' if t<28.47 else 'smirk' if t<32.53 else 'surprise' if t<33.18 else 'relieved')
  if t<28.54:shot(0,0,4.3,9.96,11,dz=-.9)
  elif t<29.5:shot(0,.6,4.72,3.94-.45*E(28.6,29.39))
  elif t<33.63:shot(0,-2.79,2.67,4.46-.52*E(29.53,31.7)+.48*pulse(32.56),8,dz=.23)
  elif t>34.95:shot(-3.32 if t<35.68 else 3.37,.93,3.43,4.36-.6*pulse(35 if t<35.68 else 35.72,.64))
 elif i==9:
  v=E(36.5,37.51)
  for k,name in enumerate(['jax','mia']):
   route=path.JAX_FOLLOWS if k==0 else path.MIA_FOLLOWS
   walk(name,route)
   progress=route.distance_fraction(route.progress(t))
   dx=(route.destination[0]-route.origin[0])*progress
   dy=(route.destination[1]-route.origin[1])*progress
   scalegum(k,(v*(.83+.09*sin(11*t))+.36*progress)*(1-E(39.82,39.95)),(dx,dy,.39-.13*v))
   if t>39.89:pose(name,(-1)**k*19,-8,.28*pulse(40,.48),28,24)
   pose(name,0,0,.09*sin(t*15),-60*(1-v),-50*(1-v))
  for k,name in enumerate(['kai','red']):
   walk(name,path.KAI_RUNS if k==0 else path.RED_RUNS)
   pose(name,(-1)**k*41*(1-E(37.76,38.28)),0,0,0,0)
  face('jax','smirk' if t<36.86 else 'effort' if t<37.68 else 'alert' if t<39.90 else 'laugh')
  face('mia','sideeye' if t<36.84 else 'focused' if t<37.91 else 'surprise' if t<39.82 else 'laugh')
  face('red','sideeye' if t<37.48 else 'alert' if t<38 else 'effort')
  face('kai','worried' if t<37.48 else 'surprise' if t<38 else 'alert')
  if t<37.82:shot(0,2.1,4.31,10.2,dx=.86,dz=1)
  else:
   dolly=E(37.82,39.65)
   shot(0,1.48-3.5*dolly,2.94,15.35-2.0*E(39.55,40.8),13.7,dx=2.71-3.85*dolly,dz=2.05-.58*dolly)
camera_cuts=(0,1.4,2.64,3.52,4.48,5.71,6.55,8.04,9.55,10.45,11.87,12.6,14.53,15.3,16.24,19.4,21.08,23.5,24.15,25.38,26.09,26.83,28.54,29.5,33.63,34.95,35.68,36.49,37.82,40.0)
cuts=[(1,0),(2,3.52),(3,6.55),(4,9.55),(235,16.24),(544,19.40),(626,21.08),(655,23.5),(691,25.38),(8,26.83),(9,36.49),(0,40.8)]
for (i,a),(_,b) in zip(cuts,cuts[1:]):
 actors.clear();bubbles.clear()
 (e.stage if i<10 else e.dual)(i)
 bpy.context.view_layer.update()
 if i==4:
  touch_finger=e.box((0,0,0),(.138,.16,.58),'ca906c',.047)
  touch_finger.hide_render=True
 objs=[x for x in e.S.objects if x.type=='MESH']
 base={x:x.matrix_world.copy() for x in objs}
 tube=[o for o in objs if abs(o.location.y+1.83)<.001]
 pieces=[o for o in objs if abs(o.scale.x-.042)<.001]
 gum_residue=[o for o in objs if abs(o.scale.x-.143)<.001 or abs(o.scale.x-.42)<.001] if i==544 else []
 residue_local={o:actors['jax']['parts']['Head'].matrix_world.inverted()@o.matrix_world for o in gum_residue}
 initial=[(x,x.location.copy(),x.rotation_euler.copy(),x.scale.copy()) for x in e.S.objects]
 dg=bpy.context.evaluated_depsgraph_get()
 models=[mesh(ob,dg) for ob in objs]
 frames=[]
 for num in range(round(a*30),round(b*30)):
  t=num/30
  for x,loc,rot,sc in initial:x.location=loc;x.rotation_euler=rot;x.scale=sc
  faces={};move(i);bpy.context.view_layer.update()
  if i==8:
   for k,name in enumerate(['kai','red']):
    a0=actors[name]
    a0['root'].location.z=0
    a0['joints']['Torso'].rotation_euler.y*=.32
    a0['root'].location.x+=.14 if k==0 else -.14
    a0['joints']['Head'].rotation_euler.y+=.21*(-1)**k*E(32.6,32.85)
    a0['joints']['Head'].rotation_euler.x+=.27*pulse(32.6,.6)
   if t>34.95:target.z+=1.04;eye.z+=1.04
   if 33.63<=t<=34.95:target.z+=.18;eye.z+=.18;H=10.62
   bpy.context.view_layer.update()
  for name, ac in actors.items():
   torso=ac['joints']['Torso']
   if i!=2 or name!='mia' or not 4.09<t<5.09:
    torso.rotation_euler.x*=.24
    torso.rotation_euler.y*=.18
  bpy.context.view_layer.update()
  if i in [1,2,3,4,8,9]:
   for name,ac in actors.items():
    if name=='jax' and (i==2 or i==1 and t>.44 or i==4 and 15.24<t<16.24):continue
    low=min((ac['parts'][side+'Leg'].matrix_world@V(pt)).z for side in ('Right ','Left ') for pt in ac['parts'][side+'Leg'].bound_box)
    jump=.28*pulse(40,.48) if i==9 and name in ('jax','mia') else 0
    ac['root'].location.z+=jump-low
   bpy.context.view_layer.update()
  if i==1:
   opening_phone()
   contact=reaction(.34,.12,.04,.25)
   if contact:
    shoulder=actors['jax']['parts']['Torso'].matrix_world@V((.68,-.20,.63))
    point_arm('kai','Right',shoulder,contact)
  if i==2:pickup_phone()
  if i==3:
   p=bpy.data.objects['Phone']
   p.location.x=actors['mia']['root'].location.x-1.38
   grip_phone('mia','Right',1)
  if i==4:press_phone()
  bpy.context.view_layer.update()
  track_camera(i,max(cut for cut in camera_cuts if t>=cut))
  assert H>0 and (eye-target).length>1
  H*=1+.048*exp(-6*(t-a))-.012*sin((t-a)*2.1)
  frame=[]
  if i in (235,544,626) and not (i==626 and t>23.05):
   from mathutils import Vector
   q=V(e.marks['preview'])-eye
   v=(target-eye).normalized();right=v.cross(V((0,0,1))).normalized()
   r=1440*(target-eye).length/(H*q.dot(v))
   framecoord=(405+r*q.dot(right),720-r*q.dot(right.cross(v)),r*.85)
  else:framecoord=None
  for ob,(_,tex) in zip(objs,models):
   file=faces.get(ob) or (bpy.path.abspath(tex.image.filepath) if tex else '')
   frame.append((np.array(ob.matrix_world,'f') if not ob.hide_render else None,file))
  frames.append((num,list(eye),list(target),H,bank,frame,framecoord))
 with open('out/scene%d.pkl'%i,'wb') as out:pickle.dump(([m[0] for m in models],frames),out,protocol=5)
 print('Baked',i,len(frames),flush=True)
