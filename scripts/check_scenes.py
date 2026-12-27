"""Open the saved scenes without running embedded scripts. Run from the project root."""
from pathlib import Path
import bpy

root = Path.cwd()
for name in ['assets/cast/Dad-V4'] + ['scenes/' + k for k in ('strings', 'floor', 'cast0', 'hold2', 'hole', 'pull1', 'reveal', 'robots', 'snap1')]:
    path = root / (name + '.blend')
    bpy.ops.wm.open_mainfile(filepath=str(path), use_scripts=False)
    scene = bpy.context.scene
    missing = [im.filepath for im in bpy.data.images if im.source == 'FILE' and im.users and not im.packed_file and not Path(bpy.path.abspath(im.filepath)).is_file()]
    print('CHECK', name, 'camera', bool(scene.camera), 'objects', len(scene.objects), 'missing', missing,flush=True)
    assert not missing and not bpy.data.libraries, name
    if name.startswith('scenes/'):
        assert scene.camera and len(scene.objects), name
