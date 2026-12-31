import hashlib,json,urllib.request,os
from pathlib import Path as P
base='https://raw.githubusercontent.com/18032010thanh-stack/jaxstory/80a4d152e7f34c38513b5b0d8279552b41dc468f/assets/cast/'
D=P(os.environ['FIDELITY_D']);D.mkdir(exist_ok=True);assets=D/'source-assets';assets.mkdir(exist_ok=True)
pin=json.load(open(P(os.environ['EP_ROOT'])/'ci/fidelity-hair-pins.json'))
for k in ('jax','ben','mom','remy','theo'):
 q=pin[k];dest=(assets/k if k!='jax' else assets);dest.mkdir(exist_ok=True)
 for n,h in [('avatar.json',q['avatar_sha256']),(q['texture'],q['texture_sha256'])]:
  raw=urllib.request.urlopen(base+k+'/'+n,timeout=75).read();assert hashlib.sha256(raw).hexdigest()==h,(k,n);(dest/n).write_bytes(raw)
 a=json.load(open(dest/'avatar.json'))['accessories'][0];assert a['id']==q['accessory_id'] and a['texture']==q['texture']
(assets/'aux-approved-source-assets.json').write_text(json.dumps({k:v for k,v in pin.items() if k!='jax'},indent=1))
