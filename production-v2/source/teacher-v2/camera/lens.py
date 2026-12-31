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
 if n==12 and 995<=i<1063:
  a=smooth((i-995)/8);u=smooth((i-1003)/31);v=smooth((i-1034)/21)
  P=V((0,.04,4.72))
  radius=5.3-1.45*a+5.7*u-.7*v
  angle=math.radians(-15+10*a+9*u+2*v)
  E=P+V((math.sin(angle)*radius,-math.cos(angle)*radius,-.66+.73*a+.33*u))
  shot(c,E,P,(radius-.36)*(4.5+1.5*a+.76*u+.46*v),.385+.026*a+.014*u-.092*v,4*(1-a))
 b.context.view_layer.update()
