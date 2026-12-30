"""Render the actual stored source pose, not a native timeline."""
import argparse,sys
from pathlib import Path
import bpy as b
sys.path.insert(0,str(Path(__file__).resolve().parent))
from relink_project_misc import restore
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--misc-dir',type=Path);p.add_argument('--output',type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
if a.misc_dir:restore(a.misc_dir)
s=b.context.scene
assert not b.data.libraries and not b.data.sounds and not b.data.movieclips
sl=b.context.preferences.studio_lights.load(str(Path(__file__).resolve().with_name('ClassScreenSoft.sl')),type='STUDIO')
s.display.shading.studio_light=sl.name
b.context.view_layer.update()
a.output.parent.mkdir(parents=True,exist_ok=True)
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.render.filepath=str(a.output.resolve());b.ops.render.render(write_still=True)
