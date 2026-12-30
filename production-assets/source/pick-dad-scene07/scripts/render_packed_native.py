"""Rehydrate genuine MISC locally and replay current S07 preserved native timelines."""
from pathlib import Path
import argparse,sys
import bpy as b
sys.path.insert(0,str(Path(__file__).resolve().parent))
from relink_project_misc import restore
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--component',required=True,choices=['court','classroom','payoff','flash'])
p.add_argument('--first',type=int,required=True);p.add_argument('--last',type=int,required=True)
p.add_argument('--misc-dir',type=Path);p.add_argument('--output',required=True,type=Path)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
ranges={'court':(1790,2176),'classroom':(2017,2067),'payoff':(2177,2255),'flash':(2256,2267)}
lo,hi=ranges[a.component]; S=b.context.scene
assert [S.frame_start,S.frame_end]==[1,hi-lo+1] and lo<=a.first<=a.last<=hi
assert not b.data.libraries and not b.data.movieclips and not b.data.sounds and not b.data.texts
assert not [i.name for i in b.data.images if i.source=='FILE' and i.users and not i.packed_file]
if a.component!='flash':
 if a.misc_dir is None:p.error('Local authorized canonical MISC directory required')
 restore(a.misc_dir.resolve())
else:assert not b.data.images
assert [S.render.resolution_x,S.render.resolution_y,S.render.fps]==[540,960,60]
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.compression=4
a.output.mkdir(parents=True,exist_ok=True)
for f in range(a.first,a.last+1):
 S.frame_set(f-lo+1);b.context.view_layer.update()
 S.render.filepath=str((a.output/f'f{f:04d}.png').resolve());b.ops.render.render(write_still=True)
