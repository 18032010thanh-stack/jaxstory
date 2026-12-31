"""Run in actual reopened Blender; enumerate all deps guarded by style_collect.
These are ephemeral private dependency paths, not public upload paths."""
import bpy as b, sys, json, hashlib
from pathlib import Path
root,dest=map(Path,sys.argv[sys.argv.index('--')+1:]);root=root.resolve()
report={}
for x in sorted(set(b.utils.blend_paths(absolute=True,packed=True))):
 p=Path(x).resolve()
 if not p.is_file() or not p.is_relative_to(root):raise RuntimeError('Locked render dependency missing/outside private job root: '+p.name)
 report[p.relative_to(root).as_posix()]={'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size}
dest.write_text(json.dumps(report,indent=2)+'\n')
