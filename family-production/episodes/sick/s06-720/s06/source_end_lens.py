"""Finish the actual whole scene, not a preview: reset source-final dust shot lens shift and clean any inherited tilt at real source cut. Only six tag frames change. No renderer."""
import bpy as b,json,sys
from pathlib import Path
S=b.context.scene;dest=Path(sys.argv[-1]).resolve();dest.mkdir(exist_ok=True,parents=True);cd=S.camera.data;reports=[]
for k in range(1041,1207):
 S.frame_set(k-1040);before=list([cd.shift_x,cd.shift_y])
 if k>=1201:
  for attr in ['shift_x','shift_y']:
   setattr(cd,attr,0.);cd.keyframe_insert(attr,frame=k-1040)
 reports.append([k,*before,*[cd.shift_x,cd.shift_y]])
S.frame_set(1);S.render.resolution_x=720;S.render.resolution_y=1280;S.render.resolution_percentage=100;assert S.render.fps==30
b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(dest/'native.blend'),compress=True);(dest/'final-cut-optics.json').write_text(json.dumps(reports))
