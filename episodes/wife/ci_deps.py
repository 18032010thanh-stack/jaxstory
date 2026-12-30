"""Rehydrate read-only public approved inputs transiently; never commit the assembled native or private reference."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import os,urllib.request as U, hashlib,zipfile,subprocess
P=Path(os.environ['JAX_COMMON']);B='https://raw.githubusercontent.com/18032010thanh-stack/jaxstory/80a4d152e7f34c38513b5b0d8279552b41dc468f/';C=B.replace('80a4d152e7f34c38513b5b0d8279552b41dc468f','528cd2dfec61b8ef20bd9cd8731ceacacb4be310')+'production-assets/source/slipper/';T='https://raw.githubusercontent.com/decadentnz03-svg/ro/ece786593e9c23d2058b876886e3035637c97817/'
def fetch(p):
 url,rel=p;d=P/rel;d.parent.mkdir(parents=True,exist_ok=True);d.write_bytes(U.urlopen(url,timeout=90).read());return d
base=['en04/assets/kenney.zip','handoff/face/RbxFacePanelRig_v0.1_MrXen0.zip','assets/cast/jax/acc_14603381296.png','assets/cast/dad/acc_63690008.png','assets/cast/rosa/avatar.json','assets/cast/theo/avatar.json','assets/cast/jax/avatar.json']
files=[(B+p,'base/'+p) for p in base]+[(C+'hydrate_blend.py','native_cast/hydrate.py'),(T+'maps/T1-original/T1-town-houses.blend','map/maps/T1-original/T1-town-houses.blend')]+[(C+'render/cast-pack-E/Slipper_Cast_Authoring.blend.part%02d'%n,'native_cast/part%02d'%n) for n in range(4)]
with ThreadPoolExecutor(5) as ex:list(ex.map(fetch,files))
d=P/'native_cast';f=d/'portable-original.blend';f.write_bytes(b''.join((d/f'part{n:02d}').read_bytes() for n in range(4)))
assert hashlib.sha256(f.read_bytes()).hexdigest()=='a504aaaf6cab73ec20d24e2098957a73d7c6530f6267594f62f31a4a08f3b666'
assert hashlib.sha256((P/'map/maps/T1-original/T1-town-houses.blend').read_bytes()).hexdigest()=='67e4d38004c58212c52f0a462712dbf6d6ef028e54e1d714bc166599c0d20f19'
with zipfile.ZipFile(P/'base/handoff/face/RbxFacePanelRig_v0.1_MrXen0.zip') as z:
 for n in z.namelist():
  if '/textures/Misc/texture.' in n:z.extract(n,d/'face')
subprocess.run(['blender','-b','--disable-autoexec',str(f),'-t','2','--python-exit-code','1','-P',str(d/'hydrate.py'),'--',str(P/'base'),str(d/'face'),str(d/'Slipper-E-Hydrated-private.blend')],check=True)
