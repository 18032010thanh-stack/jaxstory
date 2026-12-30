import os
import bpy as b
from pathlib import Path
D=Path(os.environ['DAD_S07_HELPER_OUTPUT']).resolve();D.mkdir(parents=True,exist_ok=True);(D/'proof/clean_isolated').mkdir(parents=True,exist_ok=True);(D/'native').mkdir(parents=True,exist_ok=True)
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'scripts'))
from relink_project_misc import restore
if any(i.get('face_slots_need_relink') for i in b.data.images):restore(Path(os.environ['MISC_DIR']).resolve())
S=b.context.scene
for f in range(2017,2068):
 S.frame_set(f-2016);b.context.view_layer.update()
 S.render.filepath=str(D/'native'/f'f{f}.png')
 b.ops.render.render(write_still=True)
