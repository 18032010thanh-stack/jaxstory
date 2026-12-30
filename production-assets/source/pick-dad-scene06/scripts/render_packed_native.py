"""Render any frame range from one original native timeline component (Blender 4.3.2)."""
import argparse,sys
from pathlib import Path
import bpy as b
sys.path.insert(0,str(Path(__file__).resolve().parent))
from relink_project_misc import restore
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--component-first',type=int,required=True)
p.add_argument('--first',type=int,required=True);p.add_argument('--last',type=int,required=True)
p.add_argument('--misc-dir',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
s=b.context.scene
assert not b.data.libraries and not b.data.sounds and not b.data.movieclips
assert not [i.name for i in b.data.images if i.source=='FILE' and i.users and not i.packed_file]
assert [s.frame_start,s.frame_end]==[1,303 if a.component_first==1487 else 116] and (a.component_first==1487 and 1487<=a.first<=a.last<=1789 or a.component_first==1626 and 1626<=a.first<=a.last<=1741)
if a.misc_dir:restore(a.misc_dir)
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=4
a.output.mkdir(parents=True,exist_ok=True)
for frame in range(a.first,a.last+1):
 s.frame_set(frame-a.component_first+1);b.context.view_layer.update()
 s.render.filepath=str((a.output/f'f{frame:04d}.png').resolve());b.ops.render.render(write_still=True)
