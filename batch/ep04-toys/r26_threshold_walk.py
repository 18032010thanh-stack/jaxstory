"""Repair on the exact approved R6 original bones. Keep actual authored native stance/root/carry.
Alternating swing is a continuous path between the actual previous stance and next planted toe,
not the original independent per-frame lowest-foot solver's discontinuous branch choices.
"""
import bpy as b,sys,math,hashlib,importlib.util
import numpy as np
from pathlib import Path
from mathutils import Vector as V,Quaternion as Q
PHASES=[(1,12,'Right Leg'),(13,27,'Left Leg'),(28,44,'Right Leg')]
def apply(solver_path):
 path=Path(solver_path).resolve()
 assert hashlib.sha256(path.read_bytes()).hexdigest()=='179c99d416e87275404e777719cdb90b0ad5b99b2afde413b7bb0542d4b5946a'
 S=b.context.scene;d=b.data.objects['DAD | R6']; q={}
 for f in range(1,45):
  S.frame_set(f);q[f]={k:d.pose.bones[k].rotation_quaternion.copy() for k in ['Right Leg','Left Leg']}
  q[f]['root']=d.location.copy()
  q[f]['yaw']=d.rotation_quaternion.to_euler('XYZ').z
 mod=importlib.util.spec_from_file_location('ep04_threshold_exact_original_plant',path);m=importlib.util.module_from_spec(mod);mod.loader.exec_module(m)
 p=m.TankGroundedPath(b,d,.006)
 data={};shifts={}
 for a,z,k in PHASES:
  start=q[max(1,a-1)][k];end=q[min(44,z+1)][k]
  each=[]
  _,__,neutral=p.foot(k,0,Q((1,0,0),0))
  original_sole=np.argsort(neutral[:,2])[:96]
  for f in range(a,z+1):
   t=(f-a)/(z-a);u=t*t*(3-2*t)
   base=start.slerp(end,u)
   yaw=q[f]['yaw'];r=q[f]['root'];gap=.006+.135*math.sin(math.pi*t)**1.20
   minimum=.0025+.062*math.sin(math.pi*t)**1.25
   opts=[]
   combos=[(0,0)] if f in (a,z) else [(az,ax) for az in range(-44,45,4) for ax in range(-28,29,2)]
   for az,ax in combos:
    rot=Q((0,0,1),math.radians(az))@base@Q((1,0,0),math.radians(ax))
    _,v,world0=p.foot(k,yaw,rot);actual=r.z+v.z
    toe=np.array(list(r))+world0[original_sole].mean(axis=0)
    if actual<minimum or (f not in (a,z) and (actual>.37 or abs(toe[0])<.27 or abs(toe[0])>1.72)):continue
    unary=.7*(gap-actual)**2+.000015*(az*az*1.25+ax*ax)
    opts.append((rot,actual,toe,unary,az,ax,v))
   if not opts:raise RuntimeError((f,k,'no range-valid original swing trajectory'))
   each.append(opts)
  def axes(rows):
   return (np.array([list(v[0]) for v in rows]),np.array([v[1] for v in rows]),np.array([v[2] for v in rows]),np.array([v[3] for v in rows]))
  picked=[]
  for max_dt in (.23,.27,.31,.36):
   previous=np.array([0.]);back=[];fits=True
   for j in range(1,len(each)):
    ra,za,ta,ua=axes(each[j-1]);rb,zb,tb,ub=axes(each[j])
    dq=2*np.arccos(np.minimum(1.,np.abs(ra@rb.T)))
    dist=np.linalg.norm(ta[:,None,:]-tb[None,:,:],axis=2)
    pxy=np.linalg.norm(ta[:,None,:2]-tb[None,:,:2],axis=2)
    both=(za[:,None]<.022)&(zb[None,:]<.022)
    ground_change=np.where(both,10*np.maximum(0,pxy-.028)**2,0.)
    score=previous[:,None]+ub[None,:]+.52*dq**2+1.38*dist**2+ground_change
    score=np.where((dist<=max_dt)&(dq<.205)&(~both|(pxy<.11)),score,np.inf)
    prev=np.argmin(score,axis=0);previous=np.min(score,axis=0);back.append(prev)
    if not np.any(np.isfinite(previous)):fits=False;break
   if not fits:continue
   choice=int(np.argmin(previous));ids=[choice]
   for B in reversed(back):choice=int(B[choice]);ids.append(choice)
   picked=list(reversed(ids));break
  if not picked:raise RuntimeError((a,z,k,'existing root/stance forces a non-continuous swing; no stage'))
  for i,j in enumerate(picked):
   f=a+i;r=q[f]['root'];best,actual,toe,unary,az,ax,v=each[i][j]
   data[f]={'swing_leg':k,'actual_ground_point_predicted':list(r+v),'actual_min_sole_predicted':actual,'world_stable_existing_material_sole_focus':toe.tolist(),'swing_angle':list(best),'phase_t':i/(z-a),'continuous_step_world_limit':max_dt, 'choice_offset_deg':[az,ax]}
   shifts[f]=best
 for f in range(1,45):
  S.frame_set(f);row=data[f];bone=d.pose.bones[row['swing_leg']]
  bone.rotation_quaternion=shifts[f];bone.keyframe_insert('rotation_quaternion',frame=f)
 for fc in d.animation_data.action.fcurves:
  if fc.data_path in {f'pose.bones["{k}"].rotation_quaternion' for _,__,k in PHASES}:
   for v in fc.keyframe_points:
    if 1<=v.co.x<=44:v.interpolation='LINEAR'
   fc.update()
 S.frame_set(1)
 return data
