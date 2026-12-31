import bpy as B,os
from pathlib import Path
P=Path(os.environ['DAD_ART_ROOT'])
# Source target skin luminance not white; tune same two physical fill fixtures only.
for name,energy in [('R15F S02 roadside source face fill',900),('R15F S02 gate source face fill',1450)]:
 o=B.data.objects[name]
 for fc in o.data.animation_data.action.fcurves:
  if fc.data_path=='energy':
   for k in fc.keyframe_points:
    if k.co.y>0:k.co.y=energy
B.context.scene.frame_set(322);B.context.preferences.filepaths.save_version=0;B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R15H_S02.blend'),compress=True,relative_remap=False)
