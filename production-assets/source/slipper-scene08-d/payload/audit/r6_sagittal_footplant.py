"""Stock original R6 sagittal gait. Real square sole heel/toe support
anchors transfer only at flat contact, original hip rotations only.
Swing leg abducts outward as needed, not into its mirrored opposite.
Source-ready helper; actual scene support rays remain required.
"""
import math
from mathutils import Vector as V,Quaternion as Q
class R6SagittalPlant:
 def __init__(self,b,root,joints,role,floor=-.003):
  self.b=b;self.root=root;self.j=joints;self.role=role;self.floor=floor;self.sc=root.scale.x;self.legs=('Left Leg','Right Leg');self.local={};self.hip={}
  for k in self.legs:
   o=joints[k];o.rotation_mode='QUATERNION';o.rotation_quaternion=Q((1,0,0),0)
  b.context.view_layer.update()
  for k in self.legs:
   o=joints[k];m=b.data.objects[role+' | '+k];iv=o.matrix_world.inverted_safe();self.local[k]=[iv@(m.matrix_world@v.co) for v in m.data.vertices];self.hip[k]=o.location.copy()
 def q(self,k,pitch,abd=0):return Q((0,1,0),math.radians(abd if k=='Left Leg' else -abd))@Q((1,0,0),math.radians(pitch))
 def offsets(self,k,q0):return [self.sc*(self.hip[k]+q0@v) for v in self.local[k]]
 def low(self,k,q0,preferred=None):
  a=self.offsets(k,q0);lo=min(v.z for v in a);ids=[i for i,v in enumerate(a) if abs(v.z-lo)<1e-7];i=preferred if preferred in ids else min(ids,key=lambda j:(abs(a[j].x-self.sc*self.hip[k].x),a[j].x,a[j].y));return i,a[i],a
 def solve_swing(self,k,p,root,want,flat=False):
  # Outward abduction and mild extra pitch only at genuine swing. Fixed
  # stance support remains exact original sagittal heel/toe contact.
  if flat:
   q=self.q(k,p);mn=min((v+root).z for v in self.offsets(k,q));return q,mn-self.floor,0.,p
  options=[]
  for ab in range(0,43,2):
   for extra in (0,3,6,9,12,15,18,21,24,27,30):
    pp=p+(extra if p>=0 else -extra);q=self.q(k,pp,ab);mn=min((v+root).z for v in self.offsets(k,q));gap=mn-self.floor
    if gap>=want-.0015:options.append((ab*1.25+extra*.62,ab,pp,q,gap))
   if options and min(t[0] for t in options)<=ab*1.25:break
  if not options:raise RuntimeError(('no actual swing clearance',k,p,list(root),want))
  _,ab,pp,q,gap=min(options,key=lambda w:w[0]);return q,gap,ab,pp
 def plan(self,start_xy,segments):
  records={};prev=None
  for sid,(first,last,k,p0,p1) in enumerate(segments):
   other=self.legs[1-self.legs.index(k)]
   for f in range(first,last+1):
    middle=(first+last)//2
    if f<=middle:tt=(f-first)/max(1,middle-first);tt=tt*tt*(3-2*tt);p=p0*(1-tt)
    else:tt=(f-middle)/max(1,last-middle);tt=tt*tt*(3-2*tt);p=p1*tt
    q0=self.q(k,p);pref=None if prev is None or prev['stance']!=k else prev['vertex'];vi,lo,arr=self.low(k,q0,pref)
    if f==first:
     if prev is None:
      root=V((start_xy[0],start_xy[1],self.floor-lo.z));anchor=root+lo;sub=0
     else:
      root=V(prev['root']);anchor=root+lo;anchor.z=self.floor;root=anchor-lo;sub=0
    elif vi!=prev['vertex']:
     assert abs(prev['pitch'])<1e-5,(f,p,prev['pitch'],vi,prev['vertex'])
     root0=V(prev['root']);a0=self.offsets(k,self.q(k,0))[vi];anchor=root0+a0;anchor.z=self.floor;root=anchor-lo;sub=1+prev['sub']
    else:anchor=V(prev['anchor']);root=anchor-lo;sub=prev['sub']
    u=(f-first)/max(1,last-first);wanted=.065*math.sin(math.pi*u)
    ss=max(0,min(1,(u-.13)/.87));ss=ss**1.40;ss=ss*ss*(3-2*ss);des=(-p0)*(1-ss)+(-p1)*ss;des+=max(0,math.sin(math.pi*u))*(8 if des>=0 else -8);
    if f in (first,last):des=-p
    qs,gap,ab,pp=self.solve_swing(other,des,root,wanted,flat=f in (first,last));assert gap>=-.004,(f,k,gap)
    q=dict(frame=f,stance=k,stance_id=sid,sub=sub,vertex=vi,anchor=list(anchor),root=list(root),pitch=p,stance_q=list(q0),swing_q=list(qs),swing_pitch=pp,swing_abduct=ab,swing_gap=gap,swing=other)
    records[f]=q;prev=q
  self.frames=records;return records
 def apply(self,f):
  q=self.frames[f];self.root.location=q['root'];self.root.rotation_mode='QUATERNION';self.root.rotation_quaternion=Q((1,0,0),0)
  for k,z in ((q['stance'],q['stance_q']),(q['swing'],q['swing_q'])):self.j[k].rotation_mode='QUATERNION';self.j[k].rotation_quaternion=Q(z)
  self.b.context.view_layer.update();return q
