"""Create hash-bound private runner fixture copies of already packed native textures, not public outputs.
Run inside allocated GitHub prep job, with job_dir on private runner storage before outbound-only CMS.
"""
import bpy as b,hashlib,json,sys
from pathlib import Path
root=Path(sys.argv[-1]).resolve();root.mkdir(parents=True,exist_ok=True)
d=root/'packed-texture-deps';d.mkdir(exist_ok=True)
rows={}
for im in list(b.data.images):
 if not im.packed_file:
  if im.source in ('FILE','SEQUENCE','MOVIE','TILED') and im.users:
   raise ValueError(f'Unpacked unexpected dependency: {im.name}')
  continue
 p=im.packed_file;raw=bytes(p.data);assert raw
 h=hashlib.sha256(raw).hexdigest();ext=Path(im.filepath).suffix
 if ext not in ('.jpg','.jpeg','.png','.webp','.tga','.bmp','.exr','.dds'):ext='.bin'
 q=d/(h+ext)
 if not q.exists():q.write_bytes(raw)
 rel=q.relative_to(root).as_posix();im.filepath='//'+rel;im.filepath_raw='//'+rel
 rows[rel]={'bytes':len(raw),'sha256':h}
S=b.context.scene
assert not b.data.libraries and not b.data.sounds and not b.data.movieclips and not b.data.texts
b.context.preferences.filepaths.save_version=0
dest=root/'native.blend';assert not dest.exists()
b.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
paths=set(b.utils.blend_paths(absolute=True,packed=True))
bad=[p for p in paths if not Path(p).is_file() or not Path(p).is_relative_to(root)]
assert not bad, ('INPUT_DISALLOWED_OR_NONPORTABLE',bad)
for p in paths:
 dep=Path(p);rel=dep.relative_to(root).as_posix()
 if rel not in rows:rows[rel]={'bytes':dep.stat().st_size,'sha256':hashlib.sha256(dep.read_bytes()).hexdigest()}
(root/'private-texture-dependencies.json').write_text(json.dumps({
 'scope':'native render input only, never publish plaintext; protect with outbound recipient certificate on verified runner',
 'files':dict(sorted(rows.items())),'absolute_loaded_path_count':len(paths)
},indent=2)+'\n',encoding='utf-8')
print(f'Portable private native, {len(rows)} hash-bound packed dependencies; no render')
