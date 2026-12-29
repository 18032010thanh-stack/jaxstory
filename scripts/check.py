from pathlib import Path
import json, hashlib,struct
r=Path(__file__).resolve().parents[1];p=r/'assets/kenney'
a=json.loads((p/'manifest.json').read_text())
files=a['models']+a['textures']+json.loads((p/'extra.json').read_text())
for n,h,l,*_ in files:
 data=(p/n).read_bytes()
 assert len(data)==l and hashlib.sha1(('blob %d\0'%l).encode()+data).hexdigest()==h,n
 if n.endswith('.glb'):
  g=json.loads(data[20:20+struct.unpack('<I',data[12:16])[0]])
  for im in g.get('images',[]):
   if 'uri' in im:assert ((p/n).parent/im['uri']).is_file(),n
print('Verified',len(files),'manifest entries for',len(set(f[0] for f in files)),'Kenney files')
for n in ['strings','floor','cast0','cast1','robots','hole','reveal']+[k+str(i) for k in ('pull','hold','snap') for i in range(3)]:
 data=(r/'previews'/(n+'.png')).read_bytes();assert data[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>I',data[16:20])[0]==904
print('Verified 16 preview headers')

env = r / 'assets/environment'
manifest = json.loads((env / 'manifest.json').read_text())
for name in ('tree_oak.glb', 'leafy_grass.jpg', 'wood_table_001.jpg',
             'wooden_floor_02.jpg', 'sandy_gravel.jpg'):
    entry = manifest[name]
    if not entry.get('source') or not entry.get('license'):
        raise ValueError(f'Missing provenance for {name}')
    if hashlib.sha256((env / name).read_bytes()).hexdigest() != entry['sha256']:
        raise ValueError(f'Environment asset mismatch: {name}')
for name in ('kitchen', 'yard', 'room'):
    image = (r / 'previews/environment' / (name + '.png')).read_bytes()
    if image[:8] != b'\x89PNG\r\n\x1a\n' or struct.unpack('>II', image[16:24]) != (864, 486):
        raise ValueError(f'Unexpected environment still: {name}')
print('Verified 5 environment assets and 3 style preview headers')
