"""Publish only exact official committed witness PNGs with proven provider receipts."""
import hashlib,json,os,re,shutil,sys
from pathlib import Path
from PIL import Image
from witness_scope import WITNESS_ORDINALS,exact_core,check_plan

ORD=set(WITNESS_ORDINALS)
CHUNK=re.compile(r'(\d{8})-(\d{8})-[0-9a-f]{12}')
PNG=re.compile(r'render_(\d{8})\.png')
def digest(p):
 assert p.is_file() and not p.is_symlink(),p
 return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):
 digest(p);return json.loads(p.read_text())
def actual_job(job,proof):
 a=load(proof/'root-approval.json')
 assert a['authorized_output_ordinals']==list(WITNESS_ORDINALS)
 assert a['decision']=='PASS_NATIVE_FOR_R16_CARTOON_COLOR_WITNESSES_ONLY'
 assert a['owner_style_palette_sha256']==digest(job/'owner-palette-proof.json') and a['preview_only'] is True
 p=load(proof/'plan.json');check_plan(p)
 ob=load(job/'runner-binding.json'); rec=load(job/'runner-receipt.json')
 assert ob['core']==exact_core() and ob['shard']=='shard-01' and ob['anchor']==WITNESS_ORDINALS[0]
 assert ob['fixture_test_only'] is False and rec['binding']==ob
 assert rec['status']=='runner_output_pending_external_provider_verification'
 assert ob['job_sha256']==p['job_sha256']==digest(job/'job.json')
 assert ob['plan_sha256']==digest(proof/'plan.json')
 assert ob['proof_sha256']==digest(proof/'runner-proof.json')
 pb=load(proof/'runner-proof.json')
 pr=load(proof/'job-provider-readback.json')
 assert pb['fixture_test_only'] is False and pb['provider']=='github_actions'
 assert pb['shard']==ob['shard'] and pb['plan_sha256']==ob['plan_sha256']
 assert ob['job_evidence_sha256']==pb['job_evidence']['sha256']==digest(proof/'job-provider-readback.json')
 for k in ('repository','workflow_commit','run_id','run_attempt','job_id'):
  assert a[k]==ob['run'][k]==pb[k],k
 assert pr['head_sha']==pb['workflow_commit'] and pr['run_id']==pb['run_id'] and pr['id']==pb['job_id']
 assert set(rec['frames'])=={str(f) for f in WITNESS_ORDINALS}
 return rec

def validated_outputs(job,proof):
 rec=actual_job(job,proof)
 chunks=job/'chunks'
 assert chunks.is_dir() and not chunks.is_symlink()
 found={}
 for p in chunks.glob('*/render_*.png'):
  match=PNG.fullmatch(p.name);chunk=CHUNK.fullmatch(p.parent.name)
  assert match and chunk and not p.is_symlink() and not p.parent.is_symlink()
  number=int(match.group(1))
  assert number in ORD and number not in found and int(chunk.group(1))==int(chunk.group(2))==number
  rp=p.parent/'receipt.json';rr=load(rp); frames=rr['frames']
  assert rr['first']==rr['last']==number and set(frames)=={str(number)},p.name
  r=frames[str(number)];rp2=rec['frames'][str(number)]
  assert r['width']==1080 and r['height']==1920 and r['file']==p.name and r['bytes']==p.stat().st_size
  assert r['file_sha256']==rp2['file_sha256']==digest(p)
  with Image.open(p) as im:
   assert im.format=='PNG' and im.size==(1080,1920) and im.mode in {'RGB','RGBA'}
   im.load();rgb=hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()
  assert rgb==r['decoded_rgb_sha256']==rp2['rgb_sha256']
  found[number]=(p,rp)
 assert set(found)==ORD and len(found)==len(WITNESS_ORDINALS),'missing current scope witness or excess file'
 payload=[job/'runner-binding.json',job/'runner-receipt.json',job/'job.json',proof/'plan.json',proof/'job-provider-readback.json',proof/'runner-proof.json',proof/'actual-provider-readback.json',job/'owner-palette-proof.json']
 for q in payload:digest(q)
 return found,payload

def export(job,proof,out):
 found,meta=validated_outputs(job,proof)
 assert not out.exists(),'exact artifact export path already present'
 out.mkdir(parents=False)
 for p,r in found.values():
  dst=out/p.parent.name;dst.mkdir()
  for q in (p,r):shutil.copyfile(q,dst/q.name)
 for p in meta:shutil.copyfile(p,out/p.name)
 assert len(list(out.rglob('*.png')))==len(WITNESS_ORDINALS)

if __name__=='__main__':
 assert os.getenv('GITHUB_ACTIONS')=='true' and os.getenv('RUNNER_ENVIRONMENT')=='github-hosted'
 assert os.getenv('GITHUB_REPOSITORY')=='18032010thanh-stack/jaxstory'
 job,proof,out=map(Path,sys.argv[1:])
 export(job,proof,out)
