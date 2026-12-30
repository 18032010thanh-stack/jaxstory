"""Stock R6 rigid leg gait: plant actual mesh sole vertices on fixed world anchors.
No rig edits, no scaling, no toe translation. Root height follows selected
physical supporting sole, swing leg uses unchanged original hip rotation.
"""
import math
from mathutils import Vector as V, Quaternion as Q
class RigidFootPlantPath:
 def __init__(self,b,root,joints,role,start,end,lo,hi,steps,yaw_fn,floor=-.005,path_fn=None):
  self.b=b;self.root=root;self.j=joints;self.role=role;self.start=V(start);self.end=V(end);self.path_fn=path_fn or (lambda s:self.start.lerp(self.end,s));self.lo=lo;self.hi=hi;self.steps=steps;self.yaw_fn=yaw_fn;self.floor=floor;self.sc=root.scale.x;self.side=('Left Leg','Right Leg');self.L={};self.neutral={};self.center={};self.sole={}
  for k in self.side:
   o=joints[k];o.rotation_mode='QUATERNION';o.rotation_quaternion=Q((1,0,0),0)
  b.context.view_layer.update()
  for k in self.side:
   o=joints[k];m=b.data.objects[role+' | '+k];w=o.matrix_world.inverted_safe();vv=[w@(m.matrix_world@x.co) for x in m.data.vertices];self.L[k]=vv;z=min(x.z for x in vv);ids=[i for i,x in enumerate(vv) if abs(x.z-z)<.003];assert len(ids)>=3;self.sole[k]=ids;self.center[k]=sum((vv[i] for i in ids),V())/len(ids);self.neutral[k]=o.location.copy()
 def point(self,s,k,i=None):
  r=V(self.path_fn(s));q=Q((0,0,1),self.yaw_fn(s));x=self.center[k] if i is None else self.L[k][i];return r+q@((self.neutral[k]+x)*self.sc)
 def set_leg(self,k,q):self.j[k].rotation_mode='QUATERNION';self.j[k].rotation_quaternion=q
 def verts(self,k,r,qroot,qleg):return [r+qroot@((self.neutral[k]+qleg@x)*self.sc) for x in self.L[k]]
 def solve(self,s,frame):
  s=max(0,min(1,s));r=V(self.path_fn(s));yaw=self.yaw_fn(s);qr=Q((0,0,1),yaw)
  # Equal-stride fixed foot placements. Handoff at midpoint: both original
  # rigid legs reach equal radius, allowing physically continuous support.
  i=min(self.steps,max(0,int(math.floor(s*self.steps+.5))));k=self.side[i%2];other=self.side[(i+1)%2];anchor_s=i/self.steps
  if s<=1e-8 or s>=1-1e-8:
   q0=Q((1,0,0),0);r.z=self.floor-min((qr@((self.neutral[k0]+x)*self.sc)).z for k0 in self.side for x in self.L[k0]);self.root.location=r;self.root.rotation_mode='QUATERNION';self.root.rotation_quaternion=qr
   for k0 in self.side:self.set_leg(k0,q0)
   self.b.context.view_layer.update();return dict(frame=frame,root=list(r),support_side='BOTH',support_id=None,anchor_s=s,planned_contact=None,swing_lift=0)
  # Test actual sole corner, with same fixed intended neutral placement.
  opts=[]
  for vi in self.sole[k]:
   xy=self.point(anchor_s,k,vi);loc=self.L[k][vi]*self.sc;h=qr@(self.neutral[k]*self.sc);d=V((xy.x-r.x-h.x,xy.y-r.y-h.y,0));rem=loc.length_squared-d.length_squared
   if rem<.001:continue
   d.z=-math.sqrt(rem);aim=qr.inverted()@d;q0=loc.rotation_difference(aim);rz=self.floor-h.z-d.z;r0=V((r.x,r.y,rz))
   # Actual support point is one invariant original corner; choose contact
   # edge which truly lies lowest. Difference near neutral is natural roll.
   edge=max(self.L[k][v].y for v in self.sole[k]) if s<anchor_s else min(self.L[k][v].y for v in self.sole[k]);edge_pen=abs(self.L[k][vi].y-edge)
   for twist in (0,-3,3,-6,6,-10,10,-15,15,-20,20,-30,30,-45,45):
    q=Q(aim.normalized(),math.radians(twist))@q0;vs=self.verts(k,r0,qr,q);minz=min(x.z for x in vs);pen=max(0,self.floor-minz);err=abs(minz-self.floor);opts.append((pen*100+err,edge_pen+abs(twist)*.008,-rz,vi,q,r0,minz,xy))
  assert opts,(self.role,frame,i);opts.sort(key=lambda x:(round(x[0],4),x[1],x[2]));pen,_,_,vi,qs,r0,minz,xy=opts[0];assert minz>=self.floor-.003,(self.role,frame,minz,opts[:1])
  # Swing leg moves between preceding and next fixed placements, feet clear actual floor.
  left=max(0,(i-.5)/self.steps);right=min(1,(i+.5)/self.steps);u=(s-left)/max(.001,right-left);u=max(0,min(1,u));t=u*u*(3-2*u);prev=max(0,(i-1)/self.steps);nxt=min(1,(i+1)/self.steps);a=self.point(prev,other);bb=self.point(nxt,other);target=a.lerp(bb,t);lift=.24*math.sin(math.pi*u);target.z=self.floor+lift
  hip=r0+qr@(self.neutral[other]*self.sc);loc=self.center[other]*self.sc;vec=target-hip
  # Aim the unchanged leg radius; if swing intersects floor, increase angular
  # separation from gravity until actual rigid sole is clear, no stretching.
  hxy=V((vec.x,vec.y,0));direction=hxy.normalized() if hxy.length>.0001 else qr@V((0,-1,0));qsw=None
  if i==self.steps:direction=V((self.start.x-self.end.x,self.start.y-self.end.y,0)).normalized()
  goalmin=self.floor+(min(.14,lift*.66) if .025<u<.975 else 0)
  if i==self.steps:goalmin=self.floor+max(0, min(.08,lift*.42))
  for kf in range(61):
   desired=vec+direction*(kf*.025)+V((0,0,kf*.016));
   if desired.length<.001:desired=V((0,0,-1))
   qtest=loc.rotation_difference(qr.inverted()@desired);mn=min(x.z for x in self.verts(other,r0,qr,qtest))
   if mn>=goalmin-.002:qsw=qtest;break
  assert qsw is not None,(self.role,frame,other)
  self.root.location=r0;self.root.rotation_mode='QUATERNION';self.root.rotation_quaternion=qr;self.set_leg(k,qs);self.set_leg(other,qsw);self.b.context.view_layer.update()
  actual=self.verts(k,r0,qr,qs)[vi];swmin=min(x.z for x in self.verts(other,r0,qr,qsw));return dict(frame=frame,root=list(r0),support_side=k,support_id=vi,anchor_s=anchor_s,planned_contact=[xy.x,xy.y,self.floor],actual_contact=list(actual),actual_pin_error=(actual-V((xy.x,xy.y,self.floor))).length,support_min_z=minz,swing_min_z=swmin,swing_lift=lift)
