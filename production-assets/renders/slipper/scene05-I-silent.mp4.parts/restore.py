import hashlib,json
from pathlib import Path
p=Path(__file__).resolve().parent
m=json.loads((p/'MANIFEST.json').read_text())
out=p.parent/m['output']
if out.exists():
    raise SystemExit('Output already exists; move it before restoring.')
parts=[]
for e in m['parts']:
    b=(p/e['path']).read_bytes()
    assert len(b)==e['bytes'] and hashlib.sha256(b).hexdigest()==e['sha256'],e['path']
    parts.append(b)
b=b''.join(parts)
assert len(b)==m['bytes'] and hashlib.sha256(b).hexdigest()==m['sha256']
out.write_bytes(b)
print('Exact native render restored:',out.name,m['sha256'])
