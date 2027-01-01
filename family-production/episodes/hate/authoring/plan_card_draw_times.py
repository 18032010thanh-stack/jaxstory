import bpy as b,math,sys
from pathlib import Path
from mathutils import Vector as V
p=Path(__import__('os').environ['FAMILY_EPISODE_WORK']).resolve()/'S01';s=b.context.scene
for i,rr in enumerate([(4,31),(20,55),(39,55),(127,150)],1):
 for obj in [b.data.objects[f'Heckle{i} bubble'],b.data.objects[f'Heckle{i} words']]:
  for f,flag in [(1,True),(rr[0],False),(rr[1]+1,True)]:obj.hide_viewport=flag;obj.keyframe_insert('hide_viewport',frame=f)
  for cr in obj.animation_data.action.fcurves:
   for k in cr.keyframe_points:k.interpolation='CONSTANT'
  if i==1:obj.location+=V((-1.95,-1.85,1.15))
  if i==3:obj.location+=V((-1.85,-1.5,.85))
s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(p/'native.blend'),compress=True,relative_remap=False)
