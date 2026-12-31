import os
import bpy as B
from pathlib import Path
P=Path(os.environ['DAD_ART_ROOT']);s=B.context.scene
# Separate scene-local daylight authority. Source g276 already accepted; prevent new outdoor fixtures influencing indoor shots.
for name,changes in [('R14 north broad source daylight',[(1,0),(297,0),(298,5200),(2916,5200)]),('R14 cab diffuse light',[(1,0),(1482,0),(1483,10),(2916,10)])]:
 o=B.data.objects.get(name)
 if o:
  for f,e in changes:o.data.energy=e;o.data.keyframe_insert('energy',frame=f)
s.frame_set(277);B.context.preferences.filepaths.save_version=0;B.ops.wm.save_as_mainfile(filepath=str(P/'native/V1_ART_R14S.blend'),compress=True,relative_remap=False)
