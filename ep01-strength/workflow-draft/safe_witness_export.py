"""Allowlist only actual committed exact witness outputs and numeric receipts."""
import hashlib,json,os,re,shutil,sys
from pathlib import Path
from PIL import Image
job,proof,out=map(Path,sys.argv[1:]);out.mkdir(exist_ok=True)
assert os.getenv('GITHUB_ACTIONS')=='true'
pngs=list((job/'chunks').glob('*/render_*.png'))
assert len(pngs)==6
assert {int(f.stem.split('_')[1]) for f in pngs}=={13,47,63,90,107,125}
for p in pngs:
 with Image.open(p) as im:
  assert im.size==(1080,1920) and im.mode in {'RGB','RGBA'};im.verify()
 d=out/p.parent.name;d.mkdir(exist_ok=True)
 shutil.copyfile(p,d/p.name)
 for q in p.parent.glob('*.json'):
  assert not q.is_symlink()
  shutil.copyfile(q,d/q.name)
for p in [job/'runner-binding.json',job/'runner-receipt.json',job/'job.json',proof/'plan.json',proof/'job-provider-readback.json',proof/'runner-proof.json',proof/'actual-provider-readback.json']:
 assert p.is_file() and not p.is_symlink()
 shutil.copyfile(p,out/p.name)

