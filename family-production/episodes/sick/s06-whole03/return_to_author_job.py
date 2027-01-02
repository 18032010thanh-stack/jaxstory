import bpy,sys
from pathlib import Path
J=Path(sys.argv[-1]).resolve();assert (J/'episode_global/acting-bank.blend').is_file();bpy.context.preferences.filepaths.save_version=0;bpy.context.scene.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(J/'native.blend'),compress=True,relative_remap=True)
