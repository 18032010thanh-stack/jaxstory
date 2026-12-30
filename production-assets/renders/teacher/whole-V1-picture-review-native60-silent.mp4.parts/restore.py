"""Restore exact verified native episode MP4 from ordered transport parts."""
from pathlib import Path
import hashlib,json,sys
p=Path(__file__).resolve().parent
m=json.loads((p/'MANIFEST.json').read_text())
name=m['output']
if Path(name).name != name: raise ValueError('Unsafe output')
out=Path(sys.argv[1]) if len(sys.argv)>1 else p.parent/name
tmp=out.with_suffix(out.suffix+'.partial')
if out.exists() or tmp.exists(): raise FileExistsError(out)
try:
 h=hashlib.sha256();n=0
 with tmp.open('xb') as o:
  for record in m['parts']:
   name=record['path']
   if Path(name).name!=name: raise ValueError('Unsafe part')
   data=(p/name).read_bytes()
   if len(data)!=record['bytes'] or hashlib.sha256(data).hexdigest()!=record['sha256']: raise ValueError('Bad part '+name)
   o.write(data);h.update(data);n+=len(data)
 if n!=m['bytes'] or h.hexdigest()!=m['sha256']: raise ValueError('Bad output')
 tmp.rename(out)
 print(h.hexdigest(),out)
except BaseException:
 tmp.unlink(missing_ok=True)
 raise
