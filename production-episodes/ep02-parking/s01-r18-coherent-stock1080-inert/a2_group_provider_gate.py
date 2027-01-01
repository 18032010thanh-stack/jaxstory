"""Actual GitHub-only preparation authorization: no automatic/fallback approval.
Approval is data, never downloaded executable code. Waits only in the already
admitted job that produced these exact native and numeric evidence bytes.
"""
from pathlib import Path
import argparse,base64,hashlib,json,os,re,subprocess,time
from datetime import datetime, timezone

REPO='18032010thanh-stack/jaxstory'
SCOPE=os.environ.get('EP02_SCOPE','')
ROUTES={'setup':('s01-setup',0,50),'lot':('s01-lot',51,107),'driver':('s01-driver',108,146)}
CENTRAL='jax-family-batch-20261231'
REQUIRED={'physical.json','contract.json','donor.json','cinematic.json','role-source-evidence.json',
          'canonical-donor-evidence.json','canonical-outfit-evidence.json','camera-source-intents.json'}
SHA=re.compile(r'[0-9a-f]{64}')
COMMIT=re.compile(r'[0-9a-f]{40}')
def need(condition,why):
 if not condition:raise RuntimeError(why)
def rawsha(data):return hashlib.sha256(data).hexdigest()
def sha(p):return rawsha(p.read_bytes())
def read(p):return json.loads(p.read_text())
def write(p,o):p.write_text(json.dumps(o,indent=2,ensure_ascii=False)+'\n')
def file(p):return {'path':p.name,'sha256':sha(p)}
def api(path):
 out=subprocess.run(['gh','api',path],text=True,capture_output=True,timeout=22)
 if out.returncode:raise RuntimeError('GitHub API provider/admission path unavailable')
 return json.loads(out.stdout)
def content(path,ref):
 j=api(f'repos/{REPO}/contents/{path}?ref={ref}')
 need(j.get('type')=='file' and j.get('path')==path and j.get('encoding')=='base64','Expected exact JSON approval file')
 return base64.b64decode(j['content'])
def env():
 e=os.environ
 need(e.get('GITHUB_ACTIONS')=='true' and e.get('GITHUB_REPOSITORY')==REPO and e.get('RUNNER_OS')=='Linux' and e.get('GITHUB_JOB')=='ep02-native' and SCOPE in ROUTES,'GitHub provider per distinct source group only')
 need(COMMIT.fullmatch(e.get('GITHUB_SHA','')) and e.get('GITHUB_RUN_ID','').isdigit() and e.get('GITHUB_RUN_ATTEMPT','').isdigit(),'Live exact run context required')
 return e
def provider(e):
 run,attempt=e['GITHUB_RUN_ID'],e['GITHUB_RUN_ATTEMPT']
 run_proof=api(f'repos/{REPO}/actions/runs/{run}')
 jobs=api(f'repos/{REPO}/actions/runs/{run}/attempts/{attempt}/jobs?per_page=100')
 need(run_proof['id']==int(run) and run_proof['head_sha']==e['GITHUB_SHA'] and run_proof['run_attempt']==int(attempt) and not run_proof['repository']['private'],'Unexpected runner source run')
 js=[r for r in jobs['jobs'] if r['name']=='ep02-r18-full1080-'+SCOPE and r['runner_name']==e['RUNNER_NAME'] and r['status']=='in_progress']
 need(len(js)==1 and js[0]['head_sha']==e['GITHUB_SHA'],'Could not identify a single exact active standard job')
 j=js[0]
 need('ubuntu-24.04' in j['labels'] and j['id']>0,'Non-admitted runner type')
 return {'run':run_proof,'job':j}
def gate_expected(e,job,provider_read,d):
 need(SCOPE in ROUTES,'invalid independent stock scope')
 scene,lo,hi=ROUTES[SCOPE];r=read(job/'spec.json')
 need(r['episode']=='ep02-parking' and r['scene']==scene and r['scope_key']==SCOPE and r['output_ordinals']==[lo,hi] and r['blender_first_frame']==lo+1,'wrong stock scene hard-cut scope')
 need(r['resolution']==[1080,1920] and r.get('preview_only') is False and r.get('full_candidate_only') is True and r.get('production_trial_kind')=='ep02_s01_r18_full1080_coherent_candidate','actual separate native 1080 candidate only')
 need(d['native_sha256']==sha(job/r['native_blend']) and d['frame_range']==[lo,hi],'actual scope native binding')
 q=read(job/'actual-scoped-native-equivalence.json');f=read(job/'full-source-exact-equivalence.json');m=read(job/'shared-contract-provenance.json')
 need(q['actual_scope_snapshot_sha256']==sha(job/'native.json') and q['actual_native_sha256']==d['native_sha256'] and q['actual_all_scope_rows_exact_current_whole'] and q['all24_fresh_equal_common_current'] and f['all_147_prior_source_row_fingerprints_equal'],'actual current full+scope evidence not exact')
 return {'schema':1,'episode':'ep02-parking','scene':scene,'scope_key':SCOPE,'repository':REPO,'workflow_commit':e['GITHUB_SHA'],
         'run_id':int(e['GITHUB_RUN_ID']),'run_attempt':int(e['GITHUB_RUN_ATTEMPT']),'job_id':provider_read['job']['id'],
         'native_sha256':d['native_sha256'],'snapshot_sha256':sha(job/'native.json'),
         'whole_actual_snapshot_sha256':sha(job/'full-native.json'),'actual_scope_equivalence_sha256':sha(job/'actual-scoped-native-equivalence.json'),
         'actual_full_source_equivalence_sha256':sha(job/'full-source-exact-equivalence.json'),'common_contract_sha256':m['shared_files']['contract.json'],
         'common_prior_actual_donor_sha256':m['shared_files']['donor.json'],'fresh_current_independent_neutral_sha256':sha(job/'fresh-neutral-donor.json'),
         'scope_cinematic_draft_sha256':sha(job/'cinematic-draft.json'),
         'authorized_output_ordinal_range':[lo,hi],'authorization_scope':'ep02_s01_r18_full1080_coherent_candidate','preview_only':False,'full_candidate_only':True,'resolution':[1080,1920]}
def validate_approval(g,required):
 need(all(g.get(k)==x for k,x in required.items()),'Approval does not bind exact active run/job/native/snapshot')
 ids=[g.get(k) for k in ('producer','qa','root')]
 need(all(isinstance(i,str) and bool(re.fullmatch(r'[a-z][a-z0-9-]{1,50}',i)) for i in ids) and len(set(ids))==3,'Separate actual producer, QA and Root required')
 expect='ALLOW_EXACT_R18_STOCK1080_DISTINCT_COHERENT_MOTION_ONLY_NO_STAGE_LOCK'
 need(g.get('decision')==expect and g.get('free_authorized') is True and g.get('max_free_parallel_jobs')==1,'No exact affirmative free one-lane V1.1 authorization')
 need(isinstance(g.get('why'),str) and len(g['why'].strip())>=15,'Missing actual approving rationale')
 need(COMMIT.fullmatch(g.get('evidence_commit','')) and isinstance(g.get('evidence_files'),dict) and set(g['evidence_files'])==REQUIRED,'Exact immutable evidence files required')
 need(all(SHA.fullmatch(v) for v in g['evidence_files'].values()),'Approval files must be pinned to byte checksums')
 return ids
def await_root(job,out,seconds):
 e=env();data=read(job/'native.json')
 pr=provider(e);exp=gate_expected(e,job,pr,data)
 channel="s01-r18-full1080-groups/"+SCOPE
 name=f"batch/approvals/ep02-parking/{channel}/{exp['run_id']}-{exp['run_attempt']}-{exp['job_id']}.json"
 out.mkdir(exist_ok=True)
 write(out/'approval-request.json',{**exp,'required_review_files':sorted(REQUIRED),'deadline_seconds':seconds,'expected_path':name,'root_branch':CENTRAL})
 print(f"Awaiting exact A5 and Root approval in {name} up to {seconds}s",flush=True)
 stop=time.monotonic()+seconds
 while time.monotonic()<stop:
  try:data=content(name,CENTRAL)
  except RuntimeError:
   time.sleep(14);continue
  g=json.loads(data)
  if g.get('decision')=='HOLD_NATIVE_FOR_FIX' and all(g.get(k)==v for k,v in exp.items()):raise RuntimeError('Root/A5 held exact native; no image rendering')
  ids=validate_approval(g,exp)
  break
 else:raise RuntimeError('Approval window elapsed; no rendering occurred, review actual numeric evidence before allocating a fresh approved run')
 base=name.removesuffix('.json')
 dependencies=set(read(job/'spec.json')['dependencies'])
 for f,dig in g['evidence_files'].items():
  need(f in dependencies,'Approval evidence not in exact immutable job dependencies')
  raw=content(base+'/'+f,g['evidence_commit'])
  need(rawsha(raw)==dig,'Approval evidence byte drift after Root decision')
  json.loads(raw)
  target=job/f
  need(not target.exists() and not target.is_symlink(),'Approval would overwrite an existing job dependency')
  target.write_bytes(raw)
 common=read(job/'shared-contract-provenance.json')
 for n in ('contract.json','donor.json','canonical-donor-evidence.json','canonical-outfit-evidence.json','role-source-evidence.json','camera-source-intents.json'):
  need(sha(job/n)==common['shared_files'][n],'Independent scope changed frozen full episode common '+n)
 need(sha(job/'cinematic.json')==sha(job/'cinematic-draft.json'),'Scope camera plan must equal actual strict same-provider source draft')
 phy=read(job/'physical.json')
 need(all(phy.get(k)==v for k,v in zip(('producer','qa','root'),ids)) and phy.get('status')=='PASS'
      and phy.get('native_sha256')==exp['native_sha256'] and phy.get('snapshot_sha256')==exp['snapshot_sha256'],
      'Exact independent physical review files did not match approval envelope')
 write(out/'actual-provider-readback.json',pr)
 (out/'root-approval.json').write_bytes(data)
 capacity={'schema':1,'fixture_test_only':False,'backend':'github_actions','free_authorized':True,'capacity_verified':True,
           'checked_at_utc':datetime.now(timezone.utc).isoformat(),'root_id':ids[2],'repository':REPO,
           'workflow_commit':exp['workflow_commit'],'run_id':exp['run_id'],'run_attempt':exp['run_attempt'],
           'max_free_parallel_jobs':1,'provider_capacity_evidence':file(out/'actual-provider-readback.json'),
           'authorization_evidence':file(out/'root-approval.json')}
 write(out/'capacity.json',capacity)
 return pr
def bind(job,out):
 e=env();pr=provider(e);exp=gate_expected(e,job,pr,read(job/'native.json'))
 g=read(out/'root-approval.json');validate_approval(g,exp)
 plan=read(out/'plan.json')
 desired=[exp['authorized_output_ordinal_range']]
 need(plan['core']==desired and len(plan['shards'])==1,'Provider actual one-lane core differs from exact Root/A5 approval scope')
 write(out/'job-provider-readback.json',pr['job'])
 proof={'fixture_test_only':False,'provider':'github_actions','shard':'shard-01','plan_sha256':sha(out/'plan.json'),
   'repository':REPO,'workflow_commit':exp['workflow_commit'],'run_id':exp['run_id'],'run_attempt':exp['run_attempt'],
   'job_id':exp['job_id'],'job_key':e['GITHUB_JOB'],'runner_name':e['RUNNER_NAME'],'status':'in_progress',
   'job_evidence':file(out/'job-provider-readback.json')}
 write(out/'runner-proof.json',proof)
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('phase',choices=('await-review','bind'))
 p.add_argument('job',type=Path);p.add_argument('provider_dir',type=Path)
 p.add_argument('--timeout',type=int,default=840)
 a=p.parse_args()
 need(60<=a.timeout<=900,'Bounded review timeout must be 60–900s')
 if a.phase=='await-review':await_root(a.job.resolve(),a.provider_dir.resolve(),a.timeout)
 else:bind(a.job.resolve(),a.provider_dir.resolve())
if __name__=='__main__':main()
