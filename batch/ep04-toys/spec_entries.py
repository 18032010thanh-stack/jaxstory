"""Bind verified on-disk exact native paths to the existing style tool spec; no locks or PASS."""
import json, sys, pathlib, hashlib
D=pathlib.Path(sys.argv[1]);mode=sys.argv[2];p=D/'spec.json'
s=json.loads(p.read_text());z=[]
for q in ['rebased-deps.json','rebased-donor-deps.json']:
 for a,v in json.loads((D/q).read_text())['dependencies'].items():
  path=D/a
  assert path.is_file() and path.stat().st_size==v['bytes'] and hashlib.sha256(path.read_bytes()).hexdigest()==v['sha256']
  z.append(a)
if mode=='bind':
 s['dependencies']=sorted(set(s['dependencies']+z+['rebased-deps.json','rebased-donor-deps.json','donor.native.blend','donor-inventory.json']))
elif mode=='donor':
 p.replace(D/'scene-spec.actual.json')
 s.update(native_blend='donor.native.blend',inventory='donor-inventory.json', output_ordinals=[0,0],resolution=[1080,1920])
 s['dependencies']=sorted(set(z))
else:raise ValueError(mode)
p.write_text(json.dumps(s,indent=2)+'\n')
