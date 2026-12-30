"""Render one current actual stored pose; authorized local MISC only for actor stages."""
import argparse,sys,json
from pathlib import Path
import bpy as b
sys.path.insert(0,str(Path(__file__).resolve().parent))
from relink_project_misc import restore
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--misc-dir',type=Path);p.add_argument('--output',type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
s=b.context.scene;f=s.frame_current-1
assert not b.data.libraries and not b.data.movieclips and not b.data.sounds
if f>=2346:
 assert not [o for o in s.objects if o.get('cast_id')]
 assert s.render.engine=='CYCLES' and s.cycles.samples==6 and s.cycles.seed==857 and not s.cycles.use_denoising
 assert len([o for o in s.objects if o.get('harmless_original_cloud')])==18
else:
 assert a.misc_dir;restore(a.misc_dir)
 sl=b.context.preferences.studio_lights.load(str(Path(__file__).resolve().with_name('ClassScreenSoft.sl')),type='STUDIO');s.display.shading.studio_light=sl.name
b.context.view_layer.update();a.output.mkdir(parents=True,exist_ok=True)
s.render.filepath=str((a.output/f'render_{f:04d}.png').resolve());b.ops.render.render(write_still=True)
