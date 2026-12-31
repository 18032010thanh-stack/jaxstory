"""Future producer-only GitHub step: durable RGB/receipt material before any MP4.
This is intentionally inert outside a Root-approved workflow. No artifact may
include native/dependencies, audio, user reference pixels, or rendering logs.
"""
import hashlib,json,os,sys
from pathlib import Path
TOP=Path.cwd().resolve()
sys.path.insert(0,str(TOP/'production-v1-system'))
import v1
repo='18032010thanh-stack/jaxstory'
job,proof,out=[Path(p).resolve()for p in sys.argv[1:]]
assert os.environ['GITHUB_ACTIONS']=='true' and os.environ['GITHUB_REPOSITORY']==repo
assert not out.is_relative_to(job) and not out.exists()
def sha(x):return v1.digest(x)
def read(x):return json.loads(x.read_text())
with v1.locked(job):
 j=v1.load_job(job,verify_tools=True)
 spec=j['spec'];assert spec['execution_policy']=='github_actions_only' and not v1.family.fixture(spec)
 job_sha=sha(job/'job.json')
 b=read(job/'runner-binding.json');r=read(job/'runner-receipt.json')
 p=read(proof/'plan.json');ctx=b['run']
 for k,v in {'repository':repo,'job_key':os.environ['GITHUB_JOB'],'run_id':int(os.environ['GITHUB_RUN_ID']),
             'run_attempt':int(os.environ['GITHUB_RUN_ATTEMPT']),'workflow_commit':os.environ['GITHUB_SHA'],
             'runner_name':os.environ['RUNNER_NAME']}.items():assert ctx[k]==v
 wanted=v1.runners.expand(b['core'])|{b['anchor']}
 assert b['plan_sha256']==sha(proof/'plan.json') and b['job_sha256']==job_sha and p['scene_scope']==spec['output_ordinals']
 by,_=v1.scan(job,j,deep=True)
 assert set(by)==wanted and r==v1.runners.seal(b,{n:v[1]for n,v in by.items()})
 out.mkdir(mode=0o700)
 meta=out/'safe-meta';meta.mkdir()
 files={p.name:p for p in (job/'job.json',job/'runner-binding.json',job/'runner-receipt.json',proof/'plan.json',proof/'runner-proof.json',proof/'job-provider-readback.json')}
 stamps={}
 for n,f in files.items():v1.copy_verified(f,meta/n,sha(f))
 # Put roughly 90MiB per archive, if one PNG is larger fail (do not obscure
 # outcome). Unlike count-specific exporters this follows actual authorized scope.
 budget=90*1024*1024
 packet=[];group=1;used=0
 for n in sorted(wanted):
  q,rr=by[n];expected=f'render_{n:08d}.png';relative=q.relative_to(job)
  assert q.name==expected and relative.parts[0]=='chunks' and len(relative.parts)==3
  size=q.stat().st_size
  assert 0<size<=budget
  if used+size>budget:group+=1;used=0
  if len(packet)!=group:packet.append({'packet':group,'bytes':0,'frames':{}})
  dst=out/f'safe-packet-{group:03d}'/relative
  v1.copy_verified(q,dst,rr['file_sha256'])
  packet[-1]['frames'][str(n)]={'path':relative.as_posix(),'bytes':size,'file_sha256':rr['file_sha256'],'decoded_RGB_sha256':rr['decoded_rgb_sha256']}
  packet[-1]['bytes']+=size;used+=size
  stamp=q.parent/'receipt.json';key=stamp.relative_to(job).as_posix()
  if key not in stamps:stamps[key]=sha(stamp);v1.copy_verified(stamp,meta/key,stamps[key])
 assert {int(n)for p0 in packet for n in p0['frames']}==wanted
 report={'schema':1,'status':'ACTUAL_SEALED_RAW_ONLY_NOT_FINAL_OR_COMPLETED_PROVIDER_ATTESTATION',
  'exact_job_sha256':job_sha,'provider_binding':ctx,'core':b['core'],'anchor':b['anchor'],'actual_verified_frames':len(wanted),
  'coverage':sorted(wanted),'exact_native_input_is_not_shared':True,'packets':packet,'receipt_file_sha256s':stamps,
  'meta_file_sha256s':{n:sha(q)for n,q in files.items()}}
 (meta/'raw-worker-safe-exact-manifest.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
 print(f'Actual {len(wanted)} safe verified PNG frames ready for immediate independent upload; no encode attempted.')
