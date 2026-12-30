"""Actual approved Tank rigid-limb stock-pose grounding helper.
Never changes rest bone, geometry, root scale or limb length. Source case:
original sculpt is BONE-parented, not R6 empty-pivot box. Evaluated sole
surface (including original subdivision) is sampled in original bone-local
space. A fixed world plantar anchor is held through each phase; slow rolling
may switch evaluated lowest material vertex, explicitly recorded, while
world contact does not move. Source stance handoff requires both real
surfaces on ground (not merely root Z or visual appearance).
"""
import math
import numpy as np
from mathutils import Vector as V, Quaternion as Q, Matrix
class TankGroundedPath:
 def __init__(self,b,rig,floor=0.,eval_vertices=True):
  self.b=b;self.rig=rig;self.floor=float(floor);self.scale=tuple(rig.scale);self.sc=rig.scale.x
  assert all(abs(v-self.sc)<1e-6 for v in self.scale)
  self.legs=('Left Leg','Right Leg');self.mesh={k:b.data.objects[k+' | sculpt'] for k in self.legs};self.pose={k:rig.pose.bones[k] for k in self.legs}
  for p in rig.pose.bones:p.rotation_mode='QUATERNION';p.rotation_quaternion=Q((1,0,0),0);p.location=(0,0,0);p.scale=(1,1,1)
  rig.rotation_mode='QUATERNION';rig.rotation_quaternion=Q((0,0,1),0);rig.location=(0,0,0);b.context.view_layer.update()
  self.data={};self.rest={}
  for k in self.legs:
   o=self.mesh[k];pb=self.pose[k];self.rest[k]=pb.matrix.copy();bw=rig.matrix_world@pb.matrix;ev=o.evaluated_get(b.context.evaluated_depsgraph_get());m=ev.to_mesh()
   try:self.data[k]=np.array([list(bw.inverted_safe()@ev.matrix_world@v.co) for v in m.vertices],dtype=np.float64)
   finally:ev.to_mesh_clear()
   assert len(self.data[k])>=len(o.data.vertices),'actual evaluated mesh unexpectedly smaller'
  self.frames={};self.anchor=None
 def quat(self,leg,pitch,abduct=0):
  sg=1 if leg=='Left Leg' else -1
  return Q((0,0,1),math.radians(sg*abduct))@Q((1,0,0),math.radians(pitch))
 def offsets(self,k,yaw,q):
  # Same original root scale and full original stock rest matrices.
  qr=Q((0,0,1),yaw);mat=qr.to_matrix()@self.rest[k].to_3x3()@q.to_matrix();mat=np.array(mat,dtype=np.float64)
  off=np.array(qr@self.rest[k].translation,dtype=np.float64)
  return (self.data[k]@mat.T+off)*self.sc
 def foot(self,k,yaw,q):
  ar=self.offsets(k,yaw,q);i=int(np.argmin(ar[:,2]));return i,V(ar[i]),ar
 def choose_swing(self,k,yaw,dest_pitch,root,wanted,ground_handoff=False):
  # Increase actual stock lateral angle only as needed to clear ground.
  # At handoff search tiny stock pitch change to true actual sole contact.
  if ground_handoff:
   opts=[]
   for p in np.linspace(dest_pitch-22,dest_pitch+22,89):
    p=float(p)
    def gap_at(a):
     q=self.quat(k,p,a);vi,v,_=self.foot(k,yaw,q);return q,root.z+v.z-self.floor
    q,gap=gap_at(0.)
    opts.append((abs(gap-wanted),abs(p-dest_pitch),p,0.,q,gap))
    qhi,gh=gap_at(28.)
    if gap<=wanted<=gh:
     alo,ahi=0.,28.
     for _ in range(10):
      mid=(alo+ahi)/2.;qm,gm=gap_at(mid)
      if gm<wanted:alo=mid
      else:ahi=mid
     a=ahi;q,gap=gap_at(a);opts.append((abs(gap-wanted),abs(p-dest_pitch)+a*.45,p,a,q,gap))
   safe=[x for x in opts if -.001<=x[-1]-wanted<=.003]
   best=min(safe,key=lambda x:(x[1],x[0])) if safe else min(opts,key=lambda x:(x[0],x[1]));return best[2:]
  for a in range(0,46,2):
   q=self.quat(k,dest_pitch,a);vi,v,_=self.foot(k,yaw,q);gap=root.z+v.z-self.floor
   if gap>=wanted-.002:return dest_pitch,float(a),q,gap
  raise RuntimeError(('No true swing clearance',k,dest_pitch,wanted,root))
 def plan(self,start_xy,segments):
  """Segments: (first,last,stance,pitch_start,pitch_end,yaw_start,yaw_end).
  Successive phases use true previous swing touchdown as the next fixed
  anchor; no arbitrary body translate during either stance. Angles deg,
  world yaw rad. First pose establishes both true planted soles.
  """
  current=None;records={}
  for si,seg in enumerate(segments):
   first,last,k,p0,p1,y0,y1=seg;other=self.legs[1-self.legs.index(k)]
   if current:
    root0=V(current['root']);p0=current['swing_pitch'];yaw0=current['yaw'];assert abs(yaw0-y0)<1e-5
    abduct0=current['swing_abduct'];q0=self.quat(k,p0,abduct0);vi,v,_=self.foot(k,y0,q0);anchor=root0+v;anchor.z=self.floor
   else:
    abduct0=0.;q0=self.quat(k,p0);vi,v,_=self.foot(k,y0,q0);root0=V((start_xy[0],start_xy[1],self.floor-v.z));anchor=root0+v;anchor.z=self.floor
   for f in range(first,last+1):
    u=(f-first)/max(1,last-first);t=u*u*(3-2*u);yaw=y0+(y1-y0)*t;p=p0+(p1-p0)*t
    q=self.quat(k,p,abduct0*(1-t));vi,low,arr=self.foot(k,yaw,q);root=anchor-low
    # Swing foot from back toward front, independent stock side angle.
    dest=-p;lift=.17*math.sin(math.pi*u)
    pitch,abd,qsw,gap=self.choose_swing(other,yaw,dest,root,lift,ground_handoff=f in (first,last))
    rec=dict(frame=f,stance=k,stance_id=si,planned_anchor=list(anchor),contact_eval_vertex=vi,root=list(root),yaw=yaw,stance_pitch=p,swing_pitch=pitch,swing_abduct=abd,swing_gap=gap,stance_q=list(q),swing_q=list(qsw),handoff=f in (first,last))
    if f in (first,last):assert abs(gap)<.008,('actual handoff failed',f,gap)
    records[f]=rec;current=rec
  self.frames=records;return records
 def apply(self,f,verify=True):
  rec=self.frames[f];k=rec['stance'];other=self.legs[1-self.legs.index(k)];self.rig.location=rec['root'];self.rig.rotation_quaternion=Q((0,0,1),rec['yaw'])
  self.pose[k].rotation_quaternion=Q(rec['stance_q']);self.pose[other].rotation_quaternion=Q(rec['swing_q']);self.b.context.view_layer.update()
  assert tuple(self.rig.scale)==self.scale
  if not verify:return rec
  q=dict(rec);evs={}
  # Re-read actual evaluated dependency graph, not just planned transform.
  for nm in self.legs:
   o=self.mesh[nm];ev=o.evaluated_get(self.b.context.evaluated_depsgraph_get());me=ev.to_mesh()
   try:
    vv=[ev.matrix_world@v.co for v in me.vertices];i=min(range(len(vv)),key=lambda j:vv[j].z);lo=vv[i].z;actual=vv[rec['contact_eval_vertex']] if nm==k else vv[i]
    dd=(actual-V(rec['planned_anchor'])).length if nm==k else None;evs[nm]=dict(actual_contact=list(actual),evaluated_vertex=rec['contact_eval_vertex'] if nm==k else i,min_gap=lo-self.floor,actual_pin=dd)
   finally:ev.to_mesh_clear()
  q['actual_evaluated']=evs;return q
