"""Known owner-authorized canonical Slipper-E split rebuild for runner scratch only."""
import concurrent.futures,hashlib,urllib.request,sys
from pathlib import Path
p=Path(sys.argv[1]);p.parent.mkdir(exist_ok=True,parents=True);assert not p.exists()
pin='b4cb036572b96b840bb7bb04b553ddd0688717d7'
blobs=['1b96215b9524e9bc175cf4bd45db8a53254d7b71','d680d35bce95a8631ed4a18dc22fbf4d14280a7e8',
       'e099e0c01a915bf33e5248c83e64891d2d3aa9706','7b7fae27bfc232cfc6f8879e65c71e67b6016174']
def part(n):
 url=f'https://raw.githubusercontent.com/18032010thanh-stack/jaxstory/{pin}/production-assets/source/slipper/render/cast-pack-E/Slipper_Cast_Authoring.blend.part{n:02d}'
 req=urllib.request.Request(url,headers={'User-Agent':'GitHub-Action-Pinned-Family-Source'})
 with urllib.request.urlopen(req,timeout=75) as j:d=j.read(4_000_000)
 if hashlib.sha1(f'blob {len(d)}\0'.encode()+d).hexdigest()!=blobs[n]:raise ValueError('Cast E source transport mismatch')
 return d
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as t:
 data=b''.join(t.map(part,range(4)))
assert hashlib.sha256(data).hexdigest()=='a504aaaf6cab73ec20d24e2098957a73d7c6530f6267594f62f31a4a08f3b666'
p.write_bytes(data)
