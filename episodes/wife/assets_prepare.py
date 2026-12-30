"""Make only private working arrangements. No source media or texture bytes written to git."""
from pathlib import Path
from zipfile import ZipFile
from PIL import Image
import math,io,json,hashlib,sys,urllib.request as u
here=Path(__file__).resolve().parent; A=here/'assets';A.mkdir(exist_ok=True);common=Path(__import__('os').environ.get('JAX_COMMON','/tmp/wife-common'))
base=common/'base'
with ZipFile(base/'en04/assets/kenney.zip') as z:
 for n in z.namelist():
  if n.startswith('furniture/') and n.endswith(('.glb','.png')):z.extract(n,A)
for src,dst in [('https://raw.githubusercontent.com/shorepine/kenney/3694c6879e487c108f55677be7dd2ca75b07cc3b/3d/platformer/key.glb','key.glb'),('https://raw.githubusercontent.com/shorepine/kenney/3694c6879e487c108f55677be7dd2ca75b07cc3b/3d/platformer/Textures/colormap.png','Textures/colormap.png'),('https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Assets/6927e3f720516e33929f0361d564a2c075f4b3d2/Models/MaterialsVariantsShoe/glTF-Binary/MaterialsVariantsShoe.glb','shoe.glb')]:
 d=A/dst;d.parent.mkdir(parents=True,exist_ok=True)
 if not d.exists(): d.write_bytes(u.urlopen(src).read())
# Genuine Misc artwork remains private. E.g. projecting head mesh (same native UVs as original) onto an atlas.
ids=[1,2,5,7,8,10,12,13,14,15,16,17,18,20,23,24,25,26,29,34,39,40,41,47,51,52,55,62,72,74,75,82,95,98,99,102,104,111,113,116,117,121,124,126,129,137,138,140]
with ZipFile(base/'handoff/face/RbxFacePanelRig_v0.1_MrXen0.zip') as z:
 for role,skin in [('H','e7b18a'),('W','eac5b0'),('B','c3b4b3')]:
  rgb=tuple(bytes.fromhex(skin)); dest=Image.new('RGB',(8*160,6*160),rgb)
  for j,k in enumerate(ids):
   name=next(q for q in z.namelist() if q.endswith('/Misc/texture.%04d.png'%k));im=Image.open(io.BytesIO(z.read(name))).convert('RGBA').resize((160,160),Image.Resampling.LANCZOS);dest.paste(im,((j%8)*160,(j//8)*160),im)
  dest.save(A/('Misc-'+role+'.png'))
(A/'native-misc-ids.json').write_text(json.dumps(ids))
