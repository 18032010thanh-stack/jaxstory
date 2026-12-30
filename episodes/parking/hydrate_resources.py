"""Obtains only approved public input recipes on an ephemeral runner. No publishing of native assets."""
from pathlib import Path
import urllib.request as u, json, hashlib, shutil, os, subprocess as sp, zipfile
where=Path(os.environ['RUNNER_TEMP'])/'parking'; common=where/'common';common.mkdir(exist_ok=True,parents=True); (common/'base').symlink_to(Path.cwd());repo=Path.cwd()
base='https://raw.githubusercontent.com/18032010thanh-stack/jaxstory/528cd2dfec61b8ef20bd9cd8731ceacacb4be310/production-assets/source/slipper/'
def get(url,dest,sha=None):
 dest.parent.mkdir(exist_ok=True,parents=True)
 with u.urlopen(url,timeout=150) as rr,open(dest,'wb') as f:shutil.copyfileobj(rr,f)
 if sha:assert hashlib.sha256(dest.read_bytes()).hexdigest()==sha, str(dest)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert digest(repo/'scripts/stage.py')=='e78470329cce8b2b99aa213b6205066245a7495e7c1ccbb93bbd8c3bcc2e999c'
assert digest(repo/'assets/cast/jax/avatar.json')=='ad3208ce41c21d042b13e917b6f7557e339c2986d89a0075d32d0b59f5cf6edf'
asset=common/'native_cast';asset.mkdir();transport=where/'approved.json';get(base+'locked/CAST_E/APPROVAL.json',transport)
j=json.loads(transport.read_text());assert j['status']=='OWNER_CAST_APPROVED' and j['sha256']=='a504aaaf6cab73ec20d24e2098957a73d7c6530f6267594f62f31a4a08f3b666'
native=where/'ephemeral.blend'
with native.open('wb') as out:
 for seg in j['parts']:
  p=where/seg['file'];get(base+'render/cast-pack-E/'+seg['file'],p,seg['sha256']);out.write(p.read_bytes())
assert digest(native)==j['sha256']
misc=asset/'face';misc.mkdir()
with zipfile.ZipFile(repo/'handoff/face/RbxFacePanelRig_v0.1_MrXen0.zip') as z:
 for name in z.namelist():
  q=Path(name)
  if not (len(q.parts)>=4 and 'Misc' in q.parts and q.suffix=='.png'):continue
  assert not q.is_absolute() and '..' not in q.parts
  dst=misc/q;dst.parent.mkdir(exist_ok=True,parents=True);dst.write_bytes(z.read(name))
hydrate=where/'restore.py';get(base+'hydrate_blend.py',hydrate,'d0718dec7e1a23fbe4d9025249324dddd59b2e503d46ec9129d5734afc29c735')
sp.run(['blender','-b',str(native),'--disable-autoexec','-t','2','--python-exit-code','63','-P',str(hydrate),'--',str(repo),str(misc),str(asset/'Slipper-E-Hydrated-private.blend')],check=True)
get('https://raw.githubusercontent.com/decadentnz03-svg/ro/ece786593e9c23d2058b876886e3035637c97817/maps/T1-original/T1-town-houses.blend',common/'map/maps/T1-original/T1-town-houses.blend','67e4d38004c58212c52f0a462712dbf6d6ef028e54e1d714bc166599c0d20f19')
models=[('https://raw.githubusercontent.com/Papyszoo/CC0-Public-Domain-Models/6eff5b79357bff6bf9b578f7a50b29d8cb42ed74/packs/kenney-car-kit/models/sedan/sedan.glb','sedan.glb','00049bc36f86a7ddf2ee392bd439dd6fcf2c0f326a9c75eda96ccc2661270d4a'),('https://www.getcarve.app/assets/arcade-garage-more-pickup-truck.glb','pickup.glb','fe7d1be2afea83c98354385d8aaa99ba011dd9f895f8d57f7eb9dc59a3819b2b'),('https://www.getcarve.app/assets/mini-market-shopping-cart.glb','cart.glb','5ad54d8601293e8a3d66f791b590253f1a3d32dbf844bdd1ab8928dd47005ab0')]
for url,name,sha in models:get(url,where/'props'/name,sha)
print('Verified canonical cast transport, R6, T1 and three CC0 geometry inputs. Not included in any artifact.')
