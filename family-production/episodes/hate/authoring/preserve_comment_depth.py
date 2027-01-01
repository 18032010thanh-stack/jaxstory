"""Move the nonphysical UI card to camera-side free space while preserving its projected design."""
import os,bpy as b
from pathlib import Path
p=Path(os.environ['FAMILY_EPISODE_WORK']).resolve()/'S01';s=b.context.scene;s.frame_set(136);cam=s.camera.matrix_world.translation.copy();ratio=.64
for n in ['Heckle4 words','Heckle4 bubble']:
 o=s.objects[n];o.location=cam+(o.location-cam)*ratio;o.scale*=ratio
s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(p/'native.blend'),compress=True,relative_remap=False)
