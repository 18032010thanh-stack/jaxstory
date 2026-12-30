"""Ephemeral reconstruction from already-authorized, publicly hosted fixed project inputs only.
No private URL, uploaded reference, credential, or user file enters this recipe. Never upload native intermediates."""
import hashlib,io,json,os,shutil,subprocess,sys,tarfile,time,urllib.request,zipfile
from pathlib import Path
ROOT=Path(os.environ['EP_ROOT']);C=Path(os.environ['JAX_COMMON']);N=C/'native_cast';D=ROOT/'native';N.mkdir(parents=True,exist_ok=True);D.mkdir(parents=True,exist_ok=True)
base='https://raw.githubusercontent.com/18032010thanh-stack/jaxstory/80a4d152e7f34c38513b5b0d8279552b41dc468f/'
cast='https://raw.githubusercontent.com/18032010thanh-stack/jaxstory/528cd2dfec61b8ef20bd9cd8731ceacacb4be310/production-assets/source/'
town='https://raw.githubusercontent.com/decadentnz03-svg/ro/ece786593e9c23d2058b876886e3035637c97817/maps/T1-original/'
def get(url,out,sha):
 out.parent.mkdir(exist_ok=True,parents=True)
 for i in range(3):
  try:
   data=urllib.request.urlopen(url,timeout=150).read();assert hashlib.sha256(data).hexdigest()==sha,out.name;out.write_bytes(data);return out
  except Exception:
   if i==2:raise
   time.sleep(2**i)
get(cast+'pick-dad/cast/registry.json',N/'docs/PickDad-registry.json','c3cef01de313ae045131da4246e26e35f39bd80f0790870408509f3663c84830')
get(cast+'pick-dad/scripts/relink_project_misc.py',N/'relink_project_misc.py','8608a51e7b2a04505cf138ea9d3c640853940130de1e4d5aaae8fc221e366b28')
get(cast+'slipper-s04-o/payload/assets/special/phone/smallbigsquare-phone.glb',D/'licensed-phone.glb','868e2d7b191defae7b7c8e2908d3cd41d1c7be1a940945737010590e89b35e90')
get(town+'T1-town-houses.blend',C/'map/maps/T1-original/T1-town-houses.blend','67e4d38004c58212c52f0a462712dbf6d6ef028e54e1d714bc166599c0d20f19')
food='https://raw.githubusercontent.com/shorepine/kenney/3694c6879e487c108f55677be7dd2ca75b07cc3b/3d/food/'
get(food+'utensil-spoon.glb',D/'cc0-utensil-spoon.glb','dbb39cce42ceaad607f80a3ee0b25a6f7d8f5feec3688f0c66fb585f4621e5f5')
get(food+'Textures/colormap.png',D/'Textures/colormap.png','75baf74d9483a0fc56ac21ceba346fbe16fc24a2a1bf0524c53e6bbe802e1153')
z=get(base+'handoff/face/RbxFacePanelRig_v0.1_MrXen0.zip',N/'face.zip','4d5f34b6c796979abba2c9a845d3f81625b630a953684bffee3249cf2a84a89f')
misc=N/'face/Misc';misc.mkdir(parents=True,exist_ok=True)
with zipfile.ZipFile(z) as zf:
 for fn in zf.namelist():
  if '/Misc/texture.' in fn and fn.endswith('.png') and 'prev' not in fn:(misc/Path(fn).name).write_bytes(zf.read(fn))
dig=json.loads((ROOT/'ci/cast-digests.json').read_text())
joined=N/'cast-stream.tar.zst'
with joined.open('wb') as pack:
 for i,sha in enumerate(dig):
  name='cast.tar.zst.part%02d'%(i+1);pack.write(get(cast+'pick-dad/parts/cast/'+name,N/'parts'/name,sha).read_bytes())
assert hashlib.sha256(joined.read_bytes()).hexdigest()=='41e783146b209806c93339f88c69c484c0aa83d50871b4c9944a6343f9a61302'
out=N/'original.blend'
with out.open('wb') as w:subprocess.run(['tar','--zstd','-xOf',str(joined),'cast/Pick_Dad_E4_SON_EDITABLE.blend'],check=True,stdout=w)
assert hashlib.sha256(out.read_bytes()).hexdigest()=='7fd5b6b44ddb3f010e527c852b7c2bda2f7e08f76a3f40f788a400345db47541'
subprocess.run(['blender','-b','-t','4','--disable-autoexec',str(out),'--python-exit-code','1','-P',str(N/'relink_project_misc.py'),'--','--misc-dir',str(misc),'--output',str(N/'Pick-Dad-D-Hydrated-private.blend')],check=True)
subprocess.run([sys.executable,str(ROOT/'code/prepare_atlases.py'),str(misc),str(D/'atlas')],check=True)
