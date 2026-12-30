import sys,json
from pathlib import Path
from PIL import Image
D=Path(sys.argv[1]);F=Path(sys.argv[2]);F.mkdir(exist_ok=True,parents=True)
ids=[47,102,27,113,40,133,5,34,11,29,30,2,89,114,62,95,110,80,119,15,106,137,44,1,42]
skins={'Lead':'ffedbd','Mom':'f0d7ab','Tyler':'a86841','Reporter':'ffdcb1','Teacher':'f3d9a8','Swimmer':'e9bf8e','Pupil':'f1cda3','Driver':'f4d9b4','PupilB':'d69e6b','Family':'e9b986','Classmate':'b88664'}
for nm,hh in skins.items():
 skin=tuple(bytes.fromhex(hh)); dest=Image.new('RGB',(5*192,5*192),skin)
 for i,k in enumerate(ids):
  im=Image.open(next(D.rglob('texture.%04d.png'%k))).convert('RGBA');im.thumbnail((190,190),Image.Resampling.LANCZOS)
  dest.paste(im,((i%5)*192+(192-im.width)//2,(i//5)*192+(192-im.height)//2),im)
 dest.save(F/(nm+'.png'))
(F/'index.json').write_text(json.dumps(ids))
