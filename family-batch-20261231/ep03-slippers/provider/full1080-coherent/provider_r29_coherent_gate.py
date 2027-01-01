"""Actual GitHub-only preparation authorization: no automatic/fallback approval.
Approval is data, never downloaded executable code. Waits only in the already
admitted job that produced these exact native and numeric evidence bytes.
"""
from pathlib import Path
import argparse,base64,hashlib,json,os,re,subprocess,time
from datetime import datetime, timezone

REPO='18032010thanh-stack/jaxstory'
SCOPE_KEY=os.environ.get('EP03_SCOPE','')
ROUTES={'setup':('s01-setup',0,61),'porch':('s01-porch',62,101),'rule':('s01-rule',102,163)}
assert SCOPE_KEY in ROUTES
SCENE,START,END=ROUTES[SCOPE_KEY]
FULL=(START,END)
PREVIEW_KIND='ep03_s01_r29_full1080_coherent_candidate'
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
 need(e.get('GITHUB_ACTIONS')=='true' and e.get('GITHUB_REPOSITORY')==REPO and e.get('RUNNER_OS')=='Linux','GitHub provider only')
 need(COMMIT.fullmatch(e.get('GITHUB_SHA','')) and e.get('GITHUB_RUN_ID','').isdigit() and e.get('GITHUB_RUN_ATTEMPT','').isdigit(),'Live exact run context required')
 return e
def provider(e):
 run,attempt=e['GITHUB_RUN_ID'],e['GITHUB_RUN_ATTEMPT']
 run_proof=api(f'repos/{REPO}/actions/runs/{run}')
 jobs=api(f'repos/{REPO}/actions/runs/{run}/attempts/{attempt}/jobs?per_page=100')
 need(run_proof['id']==int(run) and run_proof['head_sha']==e['GITHUB_SHA'] and run_proof['run_attempt']==int(attempt) and not run_proof['repository']['private'],'Unexpected runner source run')
 js=[r for r in jobs['jobs'] if r['name']=='ep03-native-'+SCOPE_KEY and r['runner_name']==e['RUNNER_NAME'] and r['status']=='in_progress']
 need(len(js)==1 and js[0]['head_sha']==e['GITHUB_SHA'],'Could not identify a single exact active standard job')
 j=js[0]
 need('ubuntu-24.04' in j['labels'] and j['id']>0,'Non-admitted runner type')
 return {'run':run_proof,'job':j}
def gate_expected(e,job,provider_read,d):
 r=read(job/'spec.json')
 need(r['episode']=='ep03-slippers' and r['scene']==SCENE and r.get('scope_key')==SCOPE_KEY and r['blender_first_frame']==START and r['output_ordinals']==list(FULL) and r['resolution']==[1080,1920] and r.get('preview_only') is False and r.get('full_candidate_only') is True and r.get('production_trial_kind')==PREVIEW_KIND,'Only exact distinct native1080 coherent scene admitted')
 need(d['native_sha256']==sha(job/r['native_blend']) and d['frame_range']==r['output_ordinals'],'Native evidence does not bind exact runner bytes')
 return {'schema':1,'episode':'ep03-slippers','scene':SCENE,'repository':REPO,'workflow_commit':e['GITHUB_SHA'],
         'run_id':int(e['GITHUB_RUN_ID']),'run_attempt':int(e['GITHUB_RUN_ATTEMPT']),'job_id':provider_read['job']['id'],
         'native_sha256':d['native_sha256'],'snapshot_sha256':sha(job/'native.json'),'production_candidate_only':True,'candidate_resolution':[1080,1920],'production_candidate_kind':PREVIEW_KIND,'accepted_r27_source_basis_sha256':sha(job/'accepted-r27-basis.json'),'actual_same_run_source_equivalence_sha256':sha(job/'preview-native-equivalence.json'),'actual_complete_source_164_optics_supplement_sha256':sha(job/'complete-source-causal-supplement.json'),'actual_calendar_motion_loaded_sha256':sha(job/'calendar-motion-loaded.json'),'actual_calendar_original_frozen_delta_sha256':sha(job/'calendar-frozen-delta.json'),'accepted_r29_style_basis_sha256':sha(job/'accepted-r29-style-basis.json'),'actual_r29_full1080_same_run_style_source_equivalence_sha256':sha(job/'r29-full1080-same-run-style-source-equivalence.json'),'actual_current_r29_palette_author_sha256':sha(job/'r29-palette-author.json'),'actual_current_r29_full_palette_loaded_sha256':sha(job/'r29-palette-loaded.json'),'actual_scoped_native_equivalence_sha256':sha(job/'actual-scoped-native-equivalence.json'),'actual_shared_contract_provenance_sha256':sha(job/'shared-contract-provenance.json'),'common_contract_sha256':read(job/'shared-contract-provenance.json')['shared_files']['contract.json'],'shared_historical_donor_snapshot_sha256':read(job/'shared-contract-provenance.json')['shared_files']['donor.json'],'fresh_neutral_snapshot_sha256':sha(job/'fresh-neutral-donor.json'),'scope_scene_key':SCOPE_KEY,'authorized_output_ordinals':list(range(FULL[0],FULL[1]+1))}

def validate_approval(g,required):
 need(all(g.get(k)==x for k,x in required.items()),'Approval does not bind exact active run/job/native/snapshot')
 ids=[g.get(k) for k in ('producer','qa','root')]
 need(all(isinstance(i,str) and bool(re.fullmatch(r'[a-z][a-z0-9-]{1,50}',i)) for i in ids) and len(set(ids))==3,'Separate actual producer, QA and Root required')
 need(g.get('decision')=='PASS_NATIVE_FOR_R29_FULL1080_COHERENT_CANDIDATE' and g.get('free_authorized') is True and g.get('max_free_parallel_jobs')==1,'No exact affirmative free one-lane nonfinal native full1080 whole S01 candidate authorization')
 need(isinstance(g.get('why'),str) and len(g['why'].strip())>=15,'Missing actual approving rationale')
 need(COMMIT.fullmatch(g.get('evidence_commit','')) and isinstance(g.get('evidence_files'),dict) and set(g['evidence_files'])==REQUIRED,'Exact immutable evidence files required')
 need(all(SHA.fullmatch(v) for v in g['evidence_files'].values()),'Approval files must be pinned to byte checksums')
 return ids
def await_root(job,out,seconds):
 e=env();data=read(job/'native.json')
 pr=provider(e);exp=gate_expected(e,job,pr,data)
 name=f"batch/approvals/ep03-slippers/{SCENE}/{exp['run_id']}-{exp['run_attempt']}.json"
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
 shared=read(job/'shared-contract-provenance.json')
 need(shared['shared_files']['contract.json']=='3c08cc8883cf1278e7b29506e1d0204d6553be00f2efe9afe5656bf729aba6a9','Shared contract must remain exact for all scenes')
 need(shared['shared_files']['donor.json']=='dbd0f2726666d53fc5f1d13363adcec4cdd05180feeb3b6b79709a80bf88a999','Historical shared genuine neutral donor changed')
 need(all(g['evidence_files'].get(k)==h for k,h in shared['shared_files'].items()),'A separate scope may not replace common approved contract/donor/source evidence')
 for f,dig in g['evidence_files'].items():
  need(f in dependencies,'Approval evidence not in exact immutable job dependencies')
  raw=content(base+'/'+f,g['evidence_commit'])
  need(rawsha(raw)==dig,'Approval evidence byte drift after Root decision')
  json.loads(raw)
  target=job/f
  need(not target.exists() and not target.is_symlink(),'Approval would overwrite an existing job dependency')
  target.write_bytes(raw)
 # The exact unmodified cinematic guard already checked current native against this source plan.
 # Independent review cannot weaken source-declared minima or alter the locked source evidence.
 strict=read(job/'s01-source-cinematic-strict.json');cinema=read(job/'cinematic.json');before=read(job/'cinematic-pre-advertise.json')
 need(before['actual_native_sha256']==exp['native_sha256'] and before['actual_snapshot_sha256']==exp['snapshot_sha256'] and before['strict_source_plan_sha256']==sha(job/'s01-source-cinematic-strict.json'),'Pre-advertisement cinematic actual native/plan binding changed')
 need(sha(job/'camera-source-intents.json')==before['source_camera_evidence_sha256'],'Approved source camera evidence differs from strict actual preflight')
 need(len(cinema['segments'])==len(strict['segments']) and all(all(a[k]==b[k] for k in ('range','source_ordinals','depth_context','minimum_distinct_art_hits','source_evidence')) for a,b in zip(cinema['segments'],strict['segments'])),'Approved camera evidence weakens/changes actual source depth criteria')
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
 need(plan['core']==[list(FULL)] and len(plan['shards'])==1,'Root admitted only exact distinct coherent scene one worker')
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
