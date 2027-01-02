"""Make all actual packed image bytes/paths immutable inside this runner job. Original .blend weak deps must already be in this job; fail closed."""
import bpy as b,json,sys,hashlib,os
from pathlib import Path
J=Path(b.data.filepath).parent.resolve();out=J/'packed';out.mkdir(exist_ok=True);s=json.loads((J/'spec.json').read_text());deps=set(s['dependencies']);known={}
for im in b.data.images:
 if not im.packed_file:continue
 raw=bytes(im.packed_file.data);n='packed/'+hashlib.sha256(raw).hexdigest()+('.png' if raw.startswith(b'\x89PNG')else '.dat');dest=J/n
 if not dest.exists():dest.write_bytes(raw)
 im.filepath='//'+n
 for ff in im.packed_files:
  try:ff.filepath='//'+n
  except (RuntimeError,AttributeError):pass
 deps.add(n)
for p in J.rglob('*.blend'):
 if p!=J/'native.blend' and p.is_file():deps.add(p.relative_to(J).as_posix())
b.context.preferences.filepaths.save_version=0;b.ops.file.make_paths_relative();b.ops.wm.save_as_mainfile(filepath=str(J/'native.blend'),compress=True);s['dependencies']=sorted(deps);(J/'spec.json').write_text(json.dumps(s,indent=1))
