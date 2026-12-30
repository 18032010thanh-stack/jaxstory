"""Render a stored R4 pose and outdoor guide from the exact same native geometry."""
import argparse,sys
from pathlib import Path
import bpy as b
sys.path.insert(0,str(Path(__file__).resolve().parent))
from relink_project_misc import restore
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--misc-dir',type=Path,required=True)
p.add_argument('--output',type=Path,required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
restore(a.misc_dir);s=b.context.scene
assert not b.data.libraries and not b.data.movieclips and not b.data.sounds
sl=b.context.preferences.studio_lights.load(str(Path(__file__).resolve().with_name('ClassScreenSoft.sl')),type='STUDIO')
s.display.shading.studio_light=sl.name;b.context.view_layer.update()
a.output.mkdir(parents=True,exist_ok=True);f=s.frame_current-1
def write(dst):
 dst.parent.mkdir(parents=True,exist_ok=True);s.render.filepath=str(dst.resolve());b.ops.render.render(write_still=True)
if f>=109:
 s.render.engine='CYCLES';s.use_nodes=True;s.view_settings.exposure=-.25
write(a.output/f'render_{f:04d}.png')
if f>=109:
 s.render.engine='BLENDER_WORKBENCH';s.use_nodes=False;s.view_settings.exposure=-.07
 write(a.output/'guides'/f'render_{f:04d}.png')
