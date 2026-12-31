"""Conservative V1.1 block/optics postpatch after full approved-cast native compile. These are not render calls."""
import bpy as b, sys, math as m
from pathlib import Path
from mathutils import Vector as V,Euler
from bpy_extras.object_utils import world_to_camera_view
S=b.context.scene
out=Path(sys.argv[-1])
assert not out.exists()
U=2.6;O=S.objects
def state(f):S.frame_set(f);b.context.view_layer.update()
def key(f,ob,p,v):
 if isinstance(ob,str):ob=O[ob]
 setattr(ob,p,v);ob.keyframe_insert(p,frame=f)
def xyz(f,n,x,y):
 state(f);p=O[n].location.copy();p.x=x*U;p.y=y*U;key(f,n,'location',p)
# Rotation-only spare arms; no re-scaling a cast to clear the doorway/shelf.
for f in [0,8,16]:
 xyz(f,'Redhead',-.56,2.23)
 key(f,'Redhead','rotation_euler',(0,0,m.radians(-10)))
 key(f,'Redhead Right Arm','rotation_euler',(m.radians(-17),m.radians(13),0))
# The full 164-integer check found old intermediate interpolation keys between previously sampled good poses.
# The source already cuts to a fully open door at f62. Keep the leaf and the spare sleeve stable
# for the entire continuous handoff; the active right hand still follows the shared contact animation.
for n,v in [('Lounge front door hinge',(0,0,m.radians(146))),('Redhead Left Arm',tuple(m.radians(k) for k in (-40,-65,-30)))]:
 ob=O[n]
 for fc in ob.animation_data.action.fcurves:
  if fc.data_path!='rotation_euler':continue
  for i in reversed(range(len(fc.keyframe_points))):
   kp=fc.keyframe_points[i]
   if 62<=kp.co[0]<=101:fc.keyframe_points.remove(kp,fast=True)
  fc.update()
 for f in [62,101]:
  state(f);key(f,ob,'rotation_euler',v)

# Preserve intentional handle pull, then fully fold idle wrist away from shelving after release.
pull=O['Closet cabinet pull'];saved=pull.location.copy();saved.y-=.108*U;pull.location=saved
for f in range(338,350):
 state(f);a=O['Mom Right Arm'];r=a.parent;target=pull.matrix_world.translation
 shoulder=a.matrix_world.translation; L=(V((.5,0,-1.437))*a.matrix_world.to_scale().x).length
 dx=target.x-shoulder.x;dz=target.z-shoulder.z;dmax=L*L-dx*dx-dz*dz
 if dmax>0:
  p=r.location.copy();p.y+=max(-.22*U,min(.17*U,target.y-shoulder.y-m.sqrt(dmax)))
  key(f,r,'location',p);b.context.view_layer.update()
 d=r.matrix_world.inverted()@target-a.location
 if d.length:
  key(f,a,'rotation_euler',V((.50,0,-1.437)).rotation_difference(d).to_euler('XYZ',a.rotation_euler))
for f,deg in [(350,58),(352,89),(354,108),(357,124),(363,137)]:
 state(f);key(f,'Closet heavy hinge -1','rotation_euler',(0,0,-m.radians(deg)))
for f,ang in [(351,-54),(353,-50),(355,-28),(363,-8)]:
 state(f);key(f,'Mom Right Arm','rotation_euler',tuple(m.radians(j) for j in (ang,62 if f<356 else 22,-32)))
O['Closet visible shelf 2'].location.z-=.105*U
for f in [0,415,416,423,424]:
 state(f);p=O['Original distinct pink pair on closet shelf'].location.copy();p.z=1.167*U
 key(f,'Original distinct pink pair on closet shelf','location',p)
d=O['DAD | R6']
for f in [417,422,428,433,445]:
 state(f);bh=d.pose.bones['Right Arm'];right=bh.bone.matrix_local.to_quaternion()
 bh.rotation_quaternion=right.inverted()@Euler((m.radians(27),m.radians(12),0)).to_quaternion()@right
 bh.keyframe_insert('rotation_quaternion',frame=f)
# Near-frontal tag is unchanged. Reframe exactly two optical sides changed by contact repairs.
for name,fa,fz,targets,look_up in [
 ('redhead_carries_wrapped_blue',102,133,['Redhead | Head','Blue exchange recipient gift'],.04),
 ('mom_wraps_dad',1051,1082,['Mom | Head','R6 | Head','Wrap Dad tall box'],.05)
]:
 cs=O['Camera '+name];state((fa+fz)//2)
 eye=cs.location.copy()
 pts=[]
 for f in sorted({fa,(fa+fz)//2,fz}):
  state(f)
  for n in targets:
   ob=O[n]
   if ob.type=='MESH':pts.extend(ob.matrix_world@V(p) for p in ob.bound_box)
   else:pts.append(ob.matrix_world.translation.copy()+V((0,0,.11*U)))
 # Use true geometric min/max to avoid oversampling head vertices over the handled object.
 mins=V([min(p[k] for p in pts) for k in range(3)]);maxs=V([max(p[k] for p in pts) for k in range(3)])
 q=(mins+maxs)/2+V((0,0,look_up*U))
 cs.location=eye;cs.rotation_quaternion=(q-eye).to_track_quat('-Z','Y');b.context.view_layer.update()
 pp=[world_to_camera_view(S,cs,p) for p in pts]
 adjustment=min(1.0,.411/max([.01,*[max(abs(a.x-.5),abs(a.y-.50)) for a in pp]]))
 cs.data.lens=max(17,cs.data.lens*adjustment)
 for f,t in [(fa,0),(fz,.018)]:
  p=eye.lerp(q,t);key(f,cs,'location',p);key(f,cs,'rotation_quaternion',(q-p).to_track_quat('-Z','Y'))
S.frame_set(0)
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True,relative_remap=False)
print('Native pre-lock local contact/optics correction saved. No output rendered.')
