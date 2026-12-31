"""Download re-usable free-licensed prop inputs with exact integrity checks."""
from pathlib import Path
import json,hashlib,sys,urllib.request,struct
pins=json.loads(Path(__file__).with_name('asset-pins.json').read_text())['props']
p=Path(sys.argv[1]);p.mkdir(exist_ok=True,parents=True)
for a in pins:
 f=p/a['file']
 if not f.is_file():
  req=urllib.request.Request(a['url'],headers={'User-Agent':'JaxFamily authorized CC0 asset preparation/1.0'})
  with urllib.request.urlopen(req,timeout=50) as h:
   d=h.read(20*1024*1024)
 else:d=f.read_bytes()
 assert hashlib.sha256(d).hexdigest()==a['sha256'],f'prop SHA mismatch: {f.name}'
 if f.suffix=='.glb':assert struct.unpack_from('<4sII',d)==(b'glTF',2,len(d))
 elif f.suffix=='.png':assert d.startswith(b'\x89PNG\r\n\x1a\n')
 else:raise ValueError(f)
 if not f.exists():
  q=f.with_suffix('.part');q.write_bytes(d);q.replace(f)
 print(f.name,a['license'],a['sha256'])
