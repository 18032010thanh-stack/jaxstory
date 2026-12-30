"""Verify recovered local actual native and composited frame RGB against approved actual-only receipts."""
from pathlib import Path
import hashlib,json,argparse
from PIL import Image
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('directory',type=Path);p.add_argument('--kind',choices=['native','composite'],default='native');p.add_argument('--samples',action='store_true')
a=p.parse_args()
r=json.loads(Path(__file__).resolve().parent.parent.joinpath('APPROVED_R3_ACTUAL_RECEIPTS.json').read_text());n=0
for frame,row in r['frames'].items():
 f=a.directory/f'render_{int(frame):04d}.png'
 if a.samples and not f.exists():continue
 with Image.open(f) as im:assert list(im.size)==r['size'];v=hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()
 assert v==row[a.kind]['rgb_sha256'],(frame,a.kind,'Actual decoded RGB differs')
 n+=1
assert n>0 and (a.samples or n==len(r['frames']))
print(f'{n} approved actual {a.kind} decoded RGB hashes verified')
