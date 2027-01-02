import bpy as b,sys
from pathlib import Path
s=b.context.scene;s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=720,1280,100;b.context.preferences.filepaths.save_version=0;s.frame_set(1);b.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
