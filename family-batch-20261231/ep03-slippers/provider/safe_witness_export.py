"""Allowlist exact real committed bounded witness pixels/receipts, no stale hard-coded count.
CLI only on GitHub; pure audit/export function permits synthetic regression fixture with no fake provider.
"""
import hashlib,json,os,re,shutil,sys
from pathlib import Path
from PIL import Image
import witness_scope
RECEIPTS=('runner-binding.json','runner-receipt.json','job.json')
PROVIDER=('plan.json','job-provider-readback.json','runner-proof.json','actual-provider-readback.json')
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def export(job,proof,out):
 job,proof,out=map(Path,(job,proof,out));assert not out.exists()
 scope=set(witness_scope.ORDINALS)
 plan=read(proof/'plan.json');assert plan['core']==witness_scope.core() and len(plan['shards'])==1
 rr=read(job/'runner-receipt.json');bind=read(job/'runner-binding.json')
 assert rr['binding']==bind and bind['core']==witness_scope.core()
 assert bind['job_sha256']==sha(job/'job.json') and set(rr['frames'])=={str(f)for f in scope}
 pngs=sorted((job/'chunks').glob('*/render_*.png'));ordinals=[]
 for p in pngs:
  m=re.fullmatch(r'render_(\d{8})\.png',p.name);assert m and not p.is_symlink();ordinals.append(int(m.group(1)))
 assert len(pngs)==len(witness_scope.ORDINALS) and set(ordinals)==scope and len(ordinals)==len(set(ordinals))
 actual=[]
 for p,f in zip(pngs,ordinals):
  with Image.open(p)as im:
   assert im.size==(1080,1920) and im.mode in {'RGB','RGBA'}
   im.load();rgb=hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()
  digest=sha(p);expected=rr['frames'][str(f)]
  assert digest==expected['file_sha256'] and rgb==expected['rgb_sha256']
  receipt=p.parent/'receipt.json';assert receipt.is_file()and not receipt.is_symlink()
  rec=read(receipt);row=rec['frames'][str(f)]
  assert rec['first']==rec['last']==f and rec['recorded_count']==1 and set(rec['frames'])=={str(f)}
  assert rec['lock_sha256']==bind['job_sha256'] and row['file']==p.name and row['file_sha256']==digest and row['decoded_rgb_sha256']==rgb and [row['width'],row['height']]==[1080,1920]
  actual.append((p,receipt))
 # Check everything before creating a public-safe directory. Native ciphertext was already durably uploaded.
 for f in [*(job/n for n in RECEIPTS),*(proof/n for n in PROVIDER)]:assert f.is_file() and not f.is_symlink()
 out.mkdir()
 for p,receipt in actual:
  d=out/p.parent.name;d.mkdir();shutil.copyfile(p,d/p.name);shutil.copyfile(receipt,d/receipt.name)
 for f in [*(job/n for n in RECEIPTS),*(proof/n for n in PROVIDER)]:shutil.copyfile(f,out/f.name)
 return list(witness_scope.ORDINALS)
if __name__=='__main__':
 assert os.getenv('GITHUB_ACTIONS')=='true','Actual witness exporter production CLI GitHub Actions only'
 print('Actual verified exact bounded witnessed outputs',export(*sys.argv[1:]))
