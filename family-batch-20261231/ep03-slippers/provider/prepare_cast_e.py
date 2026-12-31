"""Known owner-authorized canonical Slipper-E split rebuild for runner scratch only."""
import concurrent.futures,hashlib,urllib.request,sys
from pathlib import Path
p=Path(sys.argv[1]);p.parent.mkdir(exist_ok=True,parents=True);assert not p.exists()
pin='b4cb036572b96b840bb7bb04b553ddd0688717d7'
# Exact (byte length, Git blob SHA-1) read from the canonical pinned Git tree.
parts=[(3900000, '1b96215b9524e9bc175cf4bd45db8a53254d7b71'), (3900000, 'e099e0c01a915bf33e5248c30f8306b5f3c489e7'), (3900000, 'd055f83716779ad96317f4bbbf29b404a06a5301'), (2194379, '7b7fae27bfc232cfc6f8879e65c71e67b6016174')]
def part(n):
 size,digest=parts[n]
 url=f'https://raw.githubusercontent.com/18032010thanh-stack/jaxstory/{pin}/production-assets/source/slipper/render/cast-pack-E/Slipper_Cast_Authoring.blend.part{n:02d}'
 req=urllib.request.Request(url,headers={'User-Agent':'GitHub-Action-Pinned-Family-Source'})
 with urllib.request.urlopen(req,timeout=75) as j:
  d=j.read(size+1)
 got=hashlib.sha1(f'blob {len(d)}\0'.encode()+d).hexdigest()
 if len(d)!=size or got!=digest:raise ValueError(f'Cast E numbered split {n:02d} transport mismatch (size {len(d)}; blob {got})')
 return d
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as t:
 data=b''.join(t.map(part,range(len(parts))))
assert hashlib.sha256(data).hexdigest()=='a504aaaf6cab73ec20d24e2098957a73d7c6530f6267594f62f31a4a08f3b666'
p.write_bytes(data)
print('Cast E verified:',len(data),'bytes from all exact pinned Git blobs.')
