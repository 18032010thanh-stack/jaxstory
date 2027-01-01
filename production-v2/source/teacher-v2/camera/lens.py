import math
import bpy as b
from mathutils import Vector as V,Quaternion as Q
def smooth(t):
 t=max(0,min(1,t));return t*t*(3-2*t)
def shot(C,E,P,lens,y=.4,tilt=0,x=.5):
 q=(P-E).to_track_quat('-Z','Y')@Q((0,0,1),math.radians(tilt))
 v=V(((x-.5)*18/lens,(.5-y)*32/lens,-1)).normalized()
 C.rotation_mode='QUATERNION';C.rotation_quaternion=q@v.rotation_difference(V((0,0,-1)))
 C.location=E;C.data.lens=lens
def compose(s,c,n,f,k,i):
 if n==0 and i<31:
  u=smooth(i/21)
  E=V((4.85-4.30*u,-10.80+2.45*u-.55*math.sin(math.pi*u),8.07-2.55*u))
  L,R=[b.data.objects[r+' Head'].matrix_world@V((0,-.60,.54)) for r in ('Lead','Davis')]
  a,z=(L-E).normalized(),(R-E).normalized()
  axis=(a+z).normalized()
  rel=axis.to_track_quat('-Z','Y').inverted()@a
  lens=18*(.190+.071*u)*(-rel.z)/abs(rel.x)
  shot(c,E,E+axis,lens,.425,16*(1-smooth(i/11)),.5+.035*u)
 b.context.view_layer.update()
 if n==8 and i>=589:
  import json
  from pathlib import Path
  if 'trail' not in globals():
   global trail
   trail={int(t):V(x) for t,x in json.loads(Path(__file__).with_name('path.json').read_text()).items()}
  obj=b.data.objects['Individual paper stack sheet 08']
  center=obj.matrix_world@(sum((V(pt) for pt in obj.bound_box),V())/8)
  assert (center-trail[min(624,i)]).length<.015, (i,center)
  page=sum((trail[min(624,i+j)]*w for j,w in zip(range(-2,3),[1,2,3,2,1])),V())/9
  a=smooth((i-591)/15);z=smooth((i-606)/18);u=smooth((i-624)/23);v=smooth((i-648)/46)
  P=V((-.46,-.32,4.12)).lerp(page,a)
  E=P+V((2.85-4.55*a+.72*z-.33*u-.42*v,-8.0+3.92*a+1.28*z+.42*u+.25*v,1.05+2.55*a-2.65*z+1.55*u+.27*v))
  shot(c,E,P,23.8-4.8*a+4.3*z+4.6*u+2.2*v,.46+.052*a+.04*z,-7*math.sin(a*math.pi)+3*math.sin(z*math.pi))
 # The old edit inserted 52 extra frames at 1620. Use the actual continuous shot.
 if n==12 and 1610<=f<1642:
  t=(f-1610)/2
  a=smooth(t/4);u=smooth((t-3)/11);v=smooth((t-12)/3)
  P=V((0,.04,4.72))
  radius=5.3-1.45*a+5.7*u-.7*v
  angle=math.radians(-15+10*a+9*u+2*v)
  E=P+V((math.sin(angle)*radius,-math.cos(angle)*radius,-.66+.73*a+.33*u))
  shot(c,E,P,(radius-.36)*(4.5+1.5*a+.76*u+.46*v),.385+.026*a+.014*u-.092*v,4*(1-a))
 b.context.view_layer.update()
 # Small, scene-specific 3D arcs, preserving the source camera's projected centre.
 if n in (0,1,8,12,21):return
 def ease(l,r):return smooth((i-l)/(r-l))
 slide=height=roll=magnify=0.
 if n==2:
  # Keep the desk switch and the insert still. Drift towards the live mic in the reveal.
  if i<163:slide=-.25*(1-ease(120,161));height=.09*(1-ease(120,161))
  if i>=211:slide=.33*ease(211,244);magnify=.045*ease(211,236)
 if n==3:
  t=ease(250,279);roll=-2.8*(1-t);slide=.13*(1-t);magnify=.035*(1-t)
 if n==4 and i>=353:
  t=ease(353,384);slide=.25*t;magnify=.06*t
 if n==5 and f<598:slide=-.12*(1-ease(394,403))
 if n==6:slide=.55*(1-ease(441,474));magnify=.05*ease(445,474)
 if n==7:magnify=.082*ease(477,485)
 if n==9:
  t=ease(695,730);slide=-.38*(1-t);height=.18*(1-t)
  magnify=.034*t+.118*ease(739,745)-.022*ease(745,754)
 if n==10:slide=.29*(1-ease(765,793))
 if n==11:
  if i<820:slide=-.21*(1-ease(796,818))
  if i>=916:
   t=ease(916,942);slide=-.22*t;magnify=.066*t
 if n==13:
  t=ease(1128,1166);slide=.21*t;magnify=.035*t
 if n==14:
  t=1-ease(1083,1104);height=-.24*t;slide=.28*t
 if n==15:slide=-.66*(1-ease(1242,1269));magnify=.034*ease(1242,1267)
 if n==16:magnify=.058*ease(1272,1284)
 if n==17:height=.08*ease(1293,1308)
 if n==18:magnify=.054*ease(1319,1341)
 if n==19:
  t=ease(1347,1379);slide=-.32*(1-t);height=.16*(1-t);magnify=.06*t
 if n==20 and k>=13:
  t=ease(1427,1463);slide=.23*t;magnify=.036*t
 if not (slide or height or roll or magnify):return
 q=c.matrix_world.to_quaternion();E=c.matrix_world.translation.copy()
 d=q@V((0,0,-1));move=q@V((slide,0,height))
 if move.length>.0001:
  hit=s.ray_cast(b.context.evaluated_depsgraph_get(),E,move.normalized(),distance=move.length+.035)
  if hit[0]:move*=max(0.,min(1.,((hit[1]-E).length-.05)/move.length))
 focus={2:8.,3:5.,4:9.,5:7.,6:26.,9:6.,10:7.,11:7.,13:7.,14:8.,15:26.,17:5.,19:7.,20:8.}.get(n,8.)
 ori=d.rotation_difference((focus*d-move).normalized())@q@Q((0,0,1),math.radians(roll))
 c.matrix_world=ori.to_matrix().to_4x4();c.location=E+move;c.data.lens*=1+magnify
 b.context.view_layer.update()
 # Blender mathutils returns a live view. A camera update must not move the saved pivot.
 assert (c.matrix_world.translation-E-move).length<.0002, (n,i,tuple(E),tuple(move),tuple(c.location))
 assert (c.matrix_world.translation-E).length<.7 and c.matrix_world.translation.length>.0001, (n,i,tuple(c.location))
