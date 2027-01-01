"""Package exactly four source-style actual GitHub official raw stills. No source or private native."""
import hashlib,json,os,shutil,sys
from pathlib import Path
sys.path.insert(0,os.environ['A2_STOCK_OFFICIAL_PATH'])
import v1 as V

W=[16,37,105,115]
R='18032010thanh-stack/jaxstory'
MODE='ep02_s01_r19_stock1080_source_style_4witness_only'
def read(p):return json.loads(p.read_text())
job,proof,out=map(lambda p:Path(p).resolve(),sys.argv[1:])
E=os.environ
assert E['GITHUB_ACTIONS']=='true' and E['RUNNER_ENVIRONMENT']=='github-hosted' and E['GITHUB_REPOSITORY']==R and E['GITHUB_JOB']=='ep02-native'
with V.locked(job):
 j=V.load_job(job,verify_tools=True);spec=j['spec'];js=V.digest(job/'job.json')
 assert spec['preview_only'] is False and spec['style_witness_only'] and spec['production_trial_kind']==MODE and spec['output_ordinals']==[0,146] and spec['resolution']==[1080,1920]
 raw,miss=V.scan(job,j,deep=True)
 assert set(raw)==set(W) and set(miss)==set(range(147))-set(W)
 b=read(job/'runner-binding.json');p=read(proof/'plan.json');run=b['run']
 assert b['core']==p['core']==[[n,n]for n in W] and b['job_sha256']==js and b['plan_sha256']==V.digest(proof/'plan.json') and not b['fixture_test_only']
 for k,v in {'run_id':int(E['GITHUB_RUN_ID']),'run_attempt':int(E['GITHUB_RUN_ATTEMPT']),'workflow_commit':E['GITHUB_SHA'],'runner_name':E['RUNNER_NAME']}.items():
  assert run[k]==v
 assert read(job/'runner-receipt.json')==V.runners.seal(b,{n:r[1]for n,r in raw.items()})
 assert set(p['shards'])=={'shard-01'} and read(proof/'root-approval.json')['authorized_output_ordinals']==W
 out.mkdir(parents=True,exist_ok=False)
 # Never export Blender logs, private rendered scene dependencies, or protected source references.
 checks={}
 for n in W:
  png,r=raw[n];assert png.name==f'render_{n:08d}.png'
  shutil.copyfile(png,out/png.name)
  receipt=out/f'receipt_{n:08d}.json'
  shutil.copyfile(png.parent/'receipt.json',receipt)
  assert V.digest(out/png.name)==r['file_sha256']
  checks[str(n)]={'generated_png':png.name,'png_sha256':r['file_sha256'],'decoded_rgb_sha256':r['decoded_rgb_sha256'],
                  'receipt':receipt.name,'receipt_sha256':V.digest(receipt),'source_native_ordinal_not_source_content':2*n}
 # Raw receipts are matched to their immutable job hash; no raw job/native files in this still artifact.
 for folder,files in ((job,('runner-binding.json','runner-receipt.json')),(proof,('plan.json','runner-proof.json','job-provider-readback.json'))):
  for n in files:shutil.copyfile(folder/n,out/n)
 M={'schema':1,'mode':MODE,'github_actual_run':run,'job_sha256':js,'resolution':[1080,1920],'source_clock':[30,1],
    'verified_generated_ordinals':W,'raw':checks,'never_approved_as_stage_or_carry':True,'must_independently_review_actual_pixels':True}
 (out/'manifest.json').write_text(json.dumps(M,indent=2)+'\n')
 assert len(list(out.iterdir()))==14
 print('Exact GitHub Blender render + official decoded RGB receipts verified',W,'job SHA',js)
