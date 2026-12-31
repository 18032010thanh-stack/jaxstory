"""Allowlist actual GitHub whole-S01 PNG/receipt bundles and a motion preview.
Worker cannot attest its own completed provider status. No official picture/
stage lock here: after success, the independent coordinator must use normal
pinned runner-aggregate and only then official picture/witness/private QA.
"""
import hashlib,json,os,shutil,sys
from pathlib import Path
entry=Path(__file__).resolve()
sys.path.insert(0,str(entry.parents[2]/'production-v1-system'))
import v1 as official
job,proof,out=map(lambda x:Path(x).resolve(),sys.argv[1:])
assert os.environ.get('GITHUB_ACTIONS')=='true' and os.environ.get('GITHUB_REPOSITORY')=='18032010thanh-stack/jaxstory'
assert not out.is_relative_to(job) and not out.exists()
sha=lambda f:official.digest(f)
read=lambda p:json.loads(p.read_text())
with official.locked(job):
 j=official.load_job(job);sp=j['spec'];h=sha(job/'job.json')
 assert sp['stage']=='V1.1' and sp['scene']=='s01' and sp['episode']=='ep02-parking' and sp['production_trial_kind']=='whole_s01_v11_motion'
 assert sp['output_ordinals']==[0,146] and sp['resolution']==[1080,1920] and sp['engine']=='CYCLES'
 raw,missing=official.scan(job,j,deep=True)
 assert not missing and set(raw)==set(range(147)) and {16,105}<=set(raw)
 binding=read(job/'runner-binding.json'); receipt=read(job/'runner-receipt.json')
 assert binding['run']['run_id']==int(os.environ['GITHUB_RUN_ID']) and binding['run']['job_key']==os.environ['GITHUB_JOB']
 assert binding['run']['workflow_commit']==os.environ['GITHUB_SHA'] and binding['run']['runner_name']==os.environ['RUNNER_NAME']
 assert binding['core']==[[0,146]] and binding['job_sha256']==h and not binding['fixture_test_only']
 assert receipt==official.runners.seal(binding,{n:v[1]for n,v in raw.items()})
 plan=read(proof/'plan.json')
 assert plan['core']==[[0,146]] and len(plan['shards'])==1 and sha(proof/'plan.json')==binding['plan_sha256']
 assert sha(proof/'runner-proof.json')==binding['proof_sha256']
 assert sha(proof/'job-provider-readback.json')==binding['job_evidence_sha256']
 groups=[(0,36),(37,73),(74,110),(111,146)]
 meta=out/'motion-meta';meta.mkdir(parents=True)
 for p in [job/'job.json',job/'runner-binding.json',job/'runner-receipt.json',job/'r14-motion-equivalence.json',
      proof/'plan.json',proof/'runner-proof.json',proof/'job-provider-readback.json',proof/'actual-provider-readback.json']:
  assert p.is_file() and not p.is_symlink()
  official.copy_verified(p,meta/p.name,sha(p))
 receipts={}
 packets=[]
 for k,(first,last) in enumerate(groups,1):
  folder=out/f'motion-raw-{k}'
  f={'packet':k,'ordinals':[first,last],'png_count':last-first+1,'files':{}}
  for n in range(first,last+1):
   p,row=raw[n]; rel=p.relative_to(job)
   assert len(rel.parts)==3 and rel.parts[0]=='chunks' and p.name==f'render_{n:08}.png'
   official.copy_verified(p,folder/rel,row['file_sha256'])
   f['files'][str(n)]={'path':rel.as_posix(),'file_sha256':row['file_sha256'],'rgb_sha256':row['decoded_rgb_sha256'],'bytes':p.stat().st_size}
   stamp=p.parent/'receipt.json';key=stamp.relative_to(job).as_posix()
   if key not in receipts:
    receipts[key]=sha(stamp);official.copy_verified(stamp,meta/key,receipts[key])
  packets.append(f)
 preview=meta/'EP02_S01_V11_MUTE_GITHUB_MOTION_TRIAL.mp4'
 # Encoding only, on the worker from fully sealed actual PNGs. Deliberately
 # separate from official v1.picture(), which demands completed-run aggregation.
 with (out/'motion-encode-internal.log').open('wb') as log:
  official.encode_picture([raw[n][0]for n in range(147)],preview,log)
 video=official.probe_video(preview)
 assert video=={'size':[1080,1920],'frames':147,'fps':'30/1'}
 a=official.cmd_json(['ffprobe','-v','error','-select_streams','a','-show_entries','stream=codec_type','-of','json',str(preview)])
 assert not a['streams']
 manifest={'schema':1,'source':'Only actual GH worker Blender PNGs; no supplied source picture or audio packaged','status':'GITHUB_WORKER_MUTE_MOTION_TRIAL_PREVIEW_NOT_OFFICIAL_AGGREGATE_OR_FINAL',
  'provider':binding['run'],'job_sha256':h,'receipt_sha256':sha(meta/'runner-receipt.json'),'raw_packets':packets,
  'raw_render_receipts':receipts,'witness_ordinals':[16,105],'preview':{'name':preview.name,'sha256':sha(preview),'decoded_picture_hash':official.decoded_hash(preview),**video}}
 (meta/'whole-s01-motion-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('147 exact GitHub worker PNGs and timed 4.9s mute preview sealed; provider job still requires completed verification and whole-shot human review.')
