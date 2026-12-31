"""Allowlist only actual committed exact witness outputs and numeric receipts."""
import hashlib,json,os,re,shutil,sys
from pathlib import Path
from PIL import Image
job,proof,out=map(Path,sys.argv[1:]);out.mkdir(exist_ok=True)
assert os.getenv('GITHUB_ACTIONS')=='true'
pngs=list((job/'chunks').glob('*/render_*.png'))
from provider_gate import WITNESS_SCOPE
plan=json.loads((proof/'plan.json').read_bytes()); bound=json.loads((job/'runner-binding.json').read_bytes())
assert plan['core']==bound['core']==[[i,i] for i in WITNESS_SCOPE] and not bound['fixture_test_only']
assert len(pngs)==len(WITNESS_SCOPE)
assert {int(f.stem.split('_')[1]) for f in pngs}==set(WITNESS_SCOPE)
for p in pngs:
 assert not p.is_symlink()
 with Image.open(p) as im:
  assert im.size==(1080,1920) and im.mode in {'RGB','RGBA'};im.verify()
 with Image.open(p) as im:
  pixel_sha=hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()
 q=p.parent/'receipt.json'
 assert q.is_file() and not q.is_symlink()
 ix=str(int(p.stem.split('_')[1])); receipt=json.loads(q.read_bytes())
 row=receipt['frames'][ix]
 assert receipt['first']==int(ix)==receipt['last'] and receipt['lock_sha256']==bound['job_sha256']
 assert row['file']==p.name and row['bytes']==p.stat().st_size and row['width']==1080 and row['height']==1920
 assert row['file_sha256']==hashlib.sha256(p.read_bytes()).hexdigest() and row['decoded_rgb_sha256']==pixel_sha
 d=out/p.parent.name;d.mkdir(exist_ok=True)
 shutil.copyfile(p,d/p.name)
 shutil.copyfile(q,d/q.name)
for p in [job/'runner-binding.json',job/'runner-receipt.json',job/'job.json',proof/'plan.json',proof/'job-provider-readback.json',proof/'runner-proof.json',proof/'actual-provider-readback.json']:
 assert p.is_file() and not p.is_symlink()
 shutil.copyfile(p,out/p.name)
