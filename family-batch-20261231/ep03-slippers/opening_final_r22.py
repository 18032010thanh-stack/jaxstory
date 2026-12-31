"""Final small source-native R21 withdrawal/close optics patch. No renderer or rig modifications."""
import bpy as b,math as m,sys
from pathlib import Path
from mathutils import Vector as V,Quaternion
S=b.context.scene;O=S.objects;U=2.6;out=Path(sys.argv[-1]).resolve()
assert S.frame_end==1180 and not out.exists()
def st(f):S.frame_set(f);b.context.view_layer.update()
def key(o,f,p,v):setattr(o,p,v);o.keyframe_insert(data_path=p,frame=f)
def rem(o,p,a,z):
 for fc in o.animation_data.action.fcurves:
  if fc.data_path!=p:continue
  for i in reversed(range(len(fc.keyframe_points))):
   if a<=fc.keyframe_points[i].co[0]<=z:fc.keyframe_points.remove(fc.keyframe_points[i],fast=True)
  fc.update()
def smooth(a,z,f):
 t=max(0,min(1,(f-a)/(z-a)));return t*t*(3-2*t)
# Source narrator shared through125, Mom actual holder126; remove remaining one-frame sleeve-sleeve overlap.
gift=O['Blue exchange recipient gift'];arm=O['Redhead Right Arm'];st(125);last=gift.matrix_world.translation.copy()
rem(arm,'rotation_euler',126,133)
for f in range(126,134):
 st(f);oa=gift.matrix_world.to_quaternion()@(V((-.218,0,.155))*U)
 a=arm.matrix_world.translation+V((-.25,-.18,-.20))*U
 t=(last+oa).lerp(a,smooth(125,127,f));v=arm.parent.matrix_world.inverted()@t-arm.location
 key(arm,f,'rotation_euler',V((.5,0,-1.437)).rotation_difference(v).to_euler('XYZ',arm.rotation_euler))
# Original reference deliberately crops part of foreground paper; restore clearly visible roll center
# without widening unrelated scenery. Exact same camera eye/lens and original hero prop.
c=O['Camera narrator_wraps']
for f in (37,61):
 st(f);q=c.rotation_quaternion.copy();q=q@Quaternion((0,1,0),-.042)@Quaternion((1,0,0),-.010);key(c,f,'rotation_quaternion',q)
S.frame_set(0);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
print('R22 native source release and foreground roll optics patch; no render')
