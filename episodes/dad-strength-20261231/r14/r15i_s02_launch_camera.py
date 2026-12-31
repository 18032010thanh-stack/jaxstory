import bpy as B,os
from pathlib import Path
from mathutils import Vector as V
P=Path(os.environ['DAD_ART_ROOT']);s=B.context.scene;C=s.camera
# Source launch already horizontal and partially enters from left; small real camera follow keeps head/body readable,
# returning exactly to prior accepted wide camera at g497 and leaving all post-landing frames byte-for-byte unchanged.
s.frame_set(498);p=C.location.copy();r=C.rotation_euler.copy();m=C.data.lens;rt=r.to_quaternion()@V((1,0,0))
for f in range(480,497):
 u=(f-480)/17;u=u*u*(3-2*u);s.frame_set(f+1);C.location=p-rt*(1.85*(1-u));C.rotation_euler=r;C.data.lens=m;C.keyframe_insert('location',frame=f+1);C.keyframe_insert('rotation_euler',frame=f+1);C.data.keyframe_insert('lens',frame=f+1)
for a in [C.animation_data.action,C.data.animation_data.action]:
 for fc in a.fcurves:
  for k in fc.keyframe_points:
   if 481<=k.co.x<=497:k.interpolation='LINEAR'
s.frame_set(481);B.context.preferences.filepaths.save_version=0;B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R15I_S02.blend'),compress=True,relative_remap=False)
