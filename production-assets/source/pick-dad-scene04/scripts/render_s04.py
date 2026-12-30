"""Replay exact native Court H2 or original Forest animation spans, not draft code."""
import argparse,json,sys
from pathlib import Path
import bpy as b
sys.path.insert(0,str(Path(__file__).resolve().parent))
from relink_project_misc import restore
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('component',choices=['court','forest'])
p.add_argument('--misc-dir',type=Path,required=True)
p.add_argument('--first',type=int);p.add_argument('--last',type=int)
p.add_argument('--output',type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
manifest=json.loads((Path(__file__).resolve().parent.parent/'native_scene_manifest.json').read_text())
m=manifest['components'][a.component];s=b.context.scene
assert [s.frame_start,s.frame_end]==m['local_frame_range']
assert [s.render.resolution_x,s.render.resolution_y]==m['raw_resolution']
assert not b.data.libraries and not b.data.movieclips and not b.data.sounds
restore(a.misc_dir)
a.output.mkdir(parents=True,exist_ok=True)
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=4
count=0
for lo,hi,start in m['spans']:
 for f in range(max(lo,a.first if a.first is not None else lo),min(hi,a.last if a.last is not None else hi)+1):
  s.frame_set(start+f-lo);b.context.view_layer.update()
  s.render.filepath=str((a.output/f'f{f:04d}.png').resolve());b.ops.render.render(write_still=True);count+=1
assert count
print('rendered',a.component,count,'native scene frames')
