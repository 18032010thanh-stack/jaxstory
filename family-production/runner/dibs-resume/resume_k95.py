"""One still from an existing, unchanged R16 job. Root owns actual delivery and execution. No authoring or init."""
from pathlib import Path
import argparse, hashlib, json, os, subprocess, sys
HJOB='3d45e73a4df94b0b20ff15b01bcaa2979b80b3d574a78ed727cd8dc772f083d3'
HMAN='5ce6f41284c8d82823497bdae95f32a6c7600f1a927d6ce29f40aff881cf7680'
HNATIVE='9f72660cabc0d37c744befced6c2bf916588720bfb5796a7b0927faa8015c11d'
HSNAP='c52db3a264e8a63a878aca0a2eac43543e180faa052d90258c0af9687f263f12'
HTOOL='684db5545c178356e17bc5ff816e7f5204aca3a7f57744adf71defadd19c0abb'
REPO='18032010thanh-stack/jaxstory'
def need(ok,why):
 if not ok:raise ValueError(why)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_bytes())
def write_new(p,x):
 with p.open('x',encoding='utf8')as f:json.dump(x,f,sort_keys=True,separators=(',',':'))
def work():
 a=argparse.ArgumentParser();a.add_argument('step',choices=['restore','render']);a.add_argument('--store',type=Path,required=True);a.add_argument('--work',type=Path,required=True);a.add_argument('--tool',type=Path,required=True);a.add_argument('--runner-modules',type=Path,required=True);a.add_argument('--control-url');a.add_argument('--root-pub',type=Path);q=a.parse_args()
 os.umask(0o077);need(os.getenv('GITHUB_ACTIONS')=='true'and os.getenv('GITHUB_REPOSITORY')==REPO and os.getenv('GITHUB_RUN_ATTEMPT')=='1','fresh actual GitHub job required')
 t=Path(os.environ['RUNNER_TEMP']).resolve(strict=True);w=q.work.resolve();store=q.store.resolve(strict=True);v=q.tool.resolve(strict=True);mod=q.runner_modules.resolve(strict=True)
 need(w!=t and w.is_relative_to(t) and store.is_relative_to(t) and not (w.is_relative_to(store)or store.is_relative_to(w)),'separate disposable store and work directories required');need(sha(v)==HTOOL and sha(store/'snapshots/input-lock.json')==HMAN,'stock tool/manifest changed')
 sys.path.insert(0,str(mod));import public_v11_runner as runner
 job=w/'scene';c=w/'controller';out=w/'output'
 if q.step=='restore':
  w.mkdir(mode=0o700,parents=True,exist_ok=False);c.mkdir(mode=0o700);out.mkdir(mode=0o700)
  runner.run(c/'private-stage.log',[sys.executable,v,'restore',store,job,'input-lock',HMAN])
  sys.path.insert(0,str(v.parent));import v1
  lock=v1.load_job(job,verify_tools=True);sc=v1.plan(job,deep=True)
  need(sc['verified']==0 and sc['missing']==[[0,113]] and len(lock['files'])==65 and sha(job/'job.json')==HJOB and sha(job/'native.blend')==HNATIVE and sha(job/'native.json')==HSNAP,'wrong restored state')
  need(all(not (job/z).exists()for z in ['runner-binding.json','runner-receipt.json']),'old worker admission state carried')
  x={'context':runner.ctx(),'scope':'different GitHub worker / SAME immutable production job; no frame rendered','job_sha256':HJOB,'manifest_sha256':HMAN,'native_sha256':HNATIVE,'snapshot_sha256':HSNAP,'files':len(lock['files']),'verified':0,'missing':sc['missing']};write_new(out/'restore-public.json',x);return
 need(q.control_url and q.root_pub and q.root_pub.is_file(),'missing control endpoint or root recipient')
 need(sha(job/'job.json')==HJOB and read(out/'restore-public.json')['context']==runner.ctx(),'wrong current restore')
 expected={'job_sha256':HJOB,'manifest_sha256':HMAN,'native_sha256':HNATIVE,'snapshot_sha256':HSNAP,'restore_receipt_sha256':sha(out/'restore-public.json')};b=runner.wait_control(q.control_url,'resume-go',expected);need(b['decision']=='render_v11_witness_only'and b['restore_verified'] is True and b['witness_ordinals']==[95],'not authorized for this exact one-image continuation')
 required={'capacity.json','capacity-readback.json','authorization-evidence.json','job-provider-readback.json'}
 need(set(b['files'])==set(b['sha256'])==required,'incomplete or unexpected fresh provider inputs')
 for n in sorted(required):
  x=b['files'][n].encode();need(hashlib.sha256(x).hexdigest()==b['sha256'][n],'provider file checksum mismatch')
  with (c/n).open('xb')as f:f.write(x)
 e=runner.ctx();cap=read(c/'capacity.json');obs=read(c/'job-provider-readback.json')
 need(cap['workflow_commit']==e['workflow_commit']and cap['repository']==REPO and str(cap['run_id'])==e['run_id']and str(cap['run_attempt'])==e['run_attempt']and cap['max_free_parallel_jobs']==1 and cap['free_authorized']is True,'current free capacity not bound')
 need(obs['run_id']==int(e['run_id'])and obs['runner_name']==e['runner_name']and obs['status']=='in_progress'and int(obs['id'])>0,'wrong new active provider job')
 plan=c/'runner-plan.json';runner.run(c/'private-stage.log',[sys.executable,v,'runner-partition',job,c/'capacity.json',plan,'--workers','1','--only','95:95']);alloc=read(plan);need(alloc['job_sha256']==HJOB and alloc['shards']=={'shard-01':{'core':[[95,95]],'anchor':95}},'unexpected runner allocation')
 pf={'fixture_test_only':False,'provider':'github_actions','shard':'shard-01','plan_sha256':sha(plan),'repository':REPO,'workflow_commit':e['workflow_commit'],'run_id':int(e['run_id']),'run_attempt':int(e['run_attempt']),'job_id':int(obs['id']),'job_key':e['job'],'runner_name':e['runner_name'],'status':'in_progress','job_evidence':{'path':'job-provider-readback.json','sha256':sha(c/'job-provider-readback.json')}};write_new(c/'runner-proof.json',pf)
 cores=len(os.sched_getaffinity(0));quota=Path('/sys/fs/cgroup/cpu.max');qty=cores
 if quota.is_file():
  units,period=quota.read_text().split()[:2]
  if units!='max':qty=max(1,int(units)//int(period))
 threads=max(1,min(4,qty,cores,os.cpu_count()or 1));runner.run(c/'private-stage.log',[sys.executable,v,'render',job,'--threads',str(threads),'--runner-plan',plan,'--shard','shard-01','--runner-proof',c/'runner-proof.json'])
 need(set(read(job/'runner-receipt.json')['frames'])=={'95'},'unexpected worker raw frame set');runner.run(c/'private-stage.log',[sys.executable,v,'plan',job,'--deep'])
 write_new(out/'witness-public-receipt.json',{'context':e,'job_sha256':HJOB,'manifest_sha256':HMAN,'frame_ordinals':[95],'threads':threads,'runner_receipt_sha256':sha(job/'runner-receipt.json'),'status':'actual new GitHub PNG, not yet visually reviewed'})
 runner.encrypt_checkpoint(w,out/'witness-private.enc',q.root_pub,'witness-private',lambda p:p.parts[0]in {'scene','controller'})
if __name__=='__main__':work()
