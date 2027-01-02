"""Mirror only the unmodified official native reference-closure check to catch outside or stale data early; not an independent style collector."""
import bpy,json,sys,hashlib
from pathlib import Path
J=Path(sys.argv[-1]).resolve();s=json.loads((J/'spec.json').read_text());a={(J/n).resolve()for n in [s['native_blend'],*s['dependencies']]};refs=[]
for x in bpy.utils.blend_paths(absolute=True,packed=True):
 p=Path(x).resolve()
 if not(p.is_relative_to(J)and p.is_file()and p in a):raise ValueError('Unregistered current scene reference: '+str(p))
 refs.append(p.relative_to(J).as_posix())
(J/'dependency-source-audit.json').write_text(json.dumps({'native_sha256':hashlib.sha256((J/'native.blend').read_bytes()).hexdigest(),'paths':sorted(set(refs)),'count_with_duplicates':len(refs),'all_declared_inside_scene':True},sort_keys=True,separators=(',',':')))
