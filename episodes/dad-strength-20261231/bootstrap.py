"""Hydrate user-designated public, pinned JAX inputs within a disposable runner. Raw inputs are never uploaded."""
import os,json,shutil,hashlib,urllib.request,zipfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
SRC=Path(__file__).resolve().parent;W=Path.cwd();C=W.parent/'common';P='production-assets/source/slipper/'
J='https://raw.githubusercontent.com/18032010thanh-stack/jaxstory/80a4d152e7f34c38513b5b0d8279552b41dc468f/'
D='https://raw.githubusercontent.com/18032010thanh-stack/jaxstory/528cd2dfec61b8ef20bd9cd8731ceacacb4be310/'
T='https://raw.githubusercontent.com/decadentnz03-svg/ro/ece786593e9c23d2058b876886e3035637c97817/'
for d in ('qa','out','private/props','docs/jax/scenes'): (W/d).mkdir(parents=True,exist_ok=True)
for d in ['face','orig']:(C/'native_cast'/d).mkdir(parents=True,exist_ok=True)
def fetch(job):
 url,dest=job;dest.parent.mkdir(parents=True,exist_ok=True)
 for i in range(4):
  try:
   with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'JAX-episode-producer'}),timeout=90) as r:data=r.read()
   dest.write_bytes(data);return dest
  except Exception:
   if i==3:raise
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
r=[(T+'maps/T1-original/T1-town-houses.blend',C/'map/maps/T1-original/T1-town-houses.blend'),(J+'handoff/face/RbxFacePanelRig_v0.1_MrXen0.zip',C/'base/handoff/face/RbxFacePanelRig_v0.1_MrXen0.zip'),(J+'assets/cast/dad/acc_63690008.png',C/'base/assets/cast/dad/acc_63690008.png'),(J+'assets/cast/jax/acc_14603381296.png',C/'base/assets/cast/jax/acc_14603381296.png'),(J+'scenes/cast0.blend',W/'docs/jax/scenes/cast0.blend'),(D+P+'hydrate_blend.py',W/'hydrate_blend.py'),(D+P+'locked/CAST_E/APPROVAL.json',W/'approved.json')]
for fil in ['car/truck.glb','food/banana.glb','factory/cone.glb','furniture/kitchenFridge.glb','furniture/kitchenSink.glb','furniture/kitchenCabinet.glb','furniture/loungeSofa.glb','furniture/computerScreen.glb']:
 grp,leaf=fil.split('/');r.append((J+'assets/kenney/'+fil,(W/'private/props'/grp if grp!='furniture' else W/'private/props')/leaf))
for grp in ['car','food','factory']:r.append((J+'assets/kenney/'+grp+'/Textures/colormap.png',W/'private/props'/grp/'Textures/colormap.png'))
with ThreadPoolExecutor(6) as pool:list(pool.map(fetch,r))
assert sha(C/'map/maps/T1-original/T1-town-houses.blend')=='67e4d38004c58212c52f0a462712dbf6d6ef028e54e1d714bc166599c0d20f19'
a=json.loads((W/'approved.json').read_text());raw=C/'native_cast/orig/Slipper-Cast-E.blend'
with raw.open('wb') as out:
 for part in a['parts']:
  assert Path(part['file']).name==part['file']
  dest=fetch((D+P+'render/cast-pack-E/'+part['file'],W/part['file']));assert sha(dest)==part['sha256'] and dest.stat().st_size==part['bytes'];out.write(dest.read_bytes())
assert sha(raw)==a['sha256']=='a504aaaf6cab73ec20d24e2098957a73d7c6530f6267594f62f31a4a08f3b666'
with zipfile.ZipFile(C/'base/handoff/face/RbxFacePanelRig_v0.1_MrXen0.zip') as z:
 for i in z.infolist():
  p=Path(i.filename)
  if '/textures/Misc/texture.' in i.filename and i.filename.endswith('.png') and 'prev' not in i.filename:
   assert not p.is_absolute() and '..' not in p.parts;z.extract(i,C/'native_cast/face')
shutil.copy(SRC/'cuts.json',W/'qa/cuts-exact.json');print('Verified input pins. No original uploaded media read or transported.')
