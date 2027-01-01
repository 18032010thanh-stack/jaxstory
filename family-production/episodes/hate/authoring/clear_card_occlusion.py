import bpy as b,json
from pathlib import Path
from mathutils import Vector as V
p=Path(__import__('os').environ['FAMILY_EPISODE_WORK']).resolve()/'S01';s=b.context.scene
for n in ['Heckle2 words','Heckle2 bubble']: b.data.objects[n].location+=V((0,-2.48,1.70))
for n in ['Tracked monitor','Tracked anonymous-profile']+['Profile line '+str(i) for i in range(4)]:
 b.data.objects[n].location.x+=1.55
cam=b.data.objects['A02 unknown sender insert']
for fc in cam.animation_data.action.fcurves:
 if fc.data_path=='location' and fc.array_index==0:
  for k in fc.keyframe_points:k.co[1]+=1.55;k.handle_left[1]+=1.55;k.handle_right[1]+=1.55
s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(p/'native.blend'),compress=True,relative_remap=False)
