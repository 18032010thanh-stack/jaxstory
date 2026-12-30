import os
import bpy as b,json
from pathlib import Path
D=Path(os.environ['DAD_S07_HELPER_OUTPUT']).resolve();D.mkdir(parents=True,exist_ok=True);(D/'proof/clean_isolated').mkdir(parents=True,exist_ok=True);(D/'native').mkdir(parents=True,exist_ok=True);S=b.context.scene
assert not b.data.libraries and not b.data.movieclips and not b.data.sounds and not b.data.images and not b.data.texts
assert S.render.resolution_x==540 and S.render.resolution_y==960 and S.render.fps==60 and S.frame_start==1 and S.frame_end==12
for f in range(2256,2268):
 S.frame_set(f-2255);b.context.view_layer.update();S.render.filepath=str(D/'proof/clean_isolated'/f'f{f}.png');b.ops.render.render(write_still=True)
