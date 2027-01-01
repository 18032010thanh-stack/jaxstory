"""Locate the front-edge structural legs inside the source-motivated frame. This does not touch cast or lighting and never renders."""
import bpy as b,sys
from pathlib import Path
s=b.context.scene;o=s.objects;top=o['honey dining tabletop'];J=Path(sys.argv[sys.argv.index('--')+1]).resolve();J.mkdir(exist_ok=True,parents=True)
for v in top.data.vertices:
 if v.co.y< -3:v.co.y=-9.58-top.location.y
top.data.update()
for leg in o:
 if leg.name.startswith('table apron foot') and leg.location.y< -6:
  leg.location.y=-9.17
  sign=1 if leg.location.x>top.location.x else -1;leg.location.x=top.location.x+sign*2.51
  for v in leg.data.vertices:v.co.x=.334 if v.co.x>0 else -.334;v.co.y=.315 if v.co.y>0 else -.315
  leg.data.update()
s.frame_set(1);b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(J/'native.blend'),compress=True)
