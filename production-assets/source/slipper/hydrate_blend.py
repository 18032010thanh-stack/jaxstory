"""Restore canonical texture pixels locally, never inside the export tree."""
from pathlib import Path
import re
import sys
import bpy as b
import numpy as np

def hydrate(repo, misc):
    """Recreate reviewed texture colors from the original authorized inputs."""
    restored = []
    for prior in list(b.data.images):
        key = prior.get('canonical_texture_key')
        if not key:
            continue
        assert not prior.packed_file, prior.name
        identifier = prior.name
        if key.startswith('misc:'):
            idx = int(key.split(':', 1)[1])
            file, = misc.glob(f'R*/R*/textures/Misc/texture.{idx:04d}.png')
            colors = {tuple(m.diffuse_color[:3]) for m in b.data.materials
                      if m.node_tree and any(getattr(node, 'image', None) == prior for node in m.node_tree.nodes)}
            skin, = colors
            src = b.data.images.load(str(file), check_existing=False)
            src.scale(384, 384)
            flat = np.empty(384*384*4, dtype=np.float32)
            src.pixels.foreach_get(flat)
            b.data.images.remove(src)
            rgba = flat.reshape(-1, 4)
            alpha = rgba[:, 3:4].copy()
            rgba[:, :3] = rgba[:, :3]*alpha + np.array(skin, dtype=np.float32)*(1-alpha)
            rgba[:, 3] = 1
            rebuilt = b.data.images.new('Local restored image', 384, 384, float_buffer=True)
            rebuilt.pixels.foreach_set(flat)
            rebuilt.update()
        elif key == 'pal_hair_regrade':
            src = b.data.images.load(str(repo/'assets/cast/dad/acc_63690008.png'), check_existing=False)
            flat = np.empty(src.size[0]*src.size[1]*4, dtype=np.float32)
            src.pixels.foreach_get(flat)
            rgb = flat.reshape(-1, 4)
            rgb[:, 0] = np.clip(rgb[:, 0]*1.32+.025, 0, 1)
            rgb[:, 1] *= .72
            rgb[:, 2] *= .68
            rebuilt = b.data.images.new('Local restored image', *src.size, alpha=True)
            rebuilt.pixels.foreach_set(flat)
            rebuilt.update()
            b.data.images.remove(src)
        elif key == 'jax_hair':
            rebuilt = b.data.images.load(str(repo/'assets/cast/jax/acc_14603381296.png'), check_existing=False)
        else:
            raise ValueError(key)
        rebuilt.pack()
        prior.user_remap(rebuilt)
        b.data.images.remove(prior)
        rebuilt.name = identifier
        rebuilt.filepath = '//_local_rehydrated/'+re.sub(r'[^\w .-]', '', identifier)
        restored.append(identifier)
    assert restored, 'No externally sourced images were found in this file.'
    return restored

if __name__ == '__main__':
    repo, misc, out = (Path(x).resolve() for x in sys.argv[sys.argv.index('--')+1:])
    assert out != Path(b.data.filepath), 'Do not modify the portable copy.'
    assert not b.data.texts and not b.data.libraries and not b.data.movieclips and not b.data.sounds
    print('Restored:', hydrate(repo, misc), flush=True)
    b.context.preferences.filepaths.save_version = 0
    b.ops.wm.save_as_mainfile(filepath=str(out), compress=True, relative_remap=False)
