"""Actual whole V1.2 scene production on the owner's 720 profile; no preview."""
from pathlib import Path
import argparse,hashlib,os,sys

def need(v,m):
    if not v:raise RuntimeError(m)
def main():
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--job',type=Path,required=True);p.add_argument('--tool',type=Path,required=True);p.add_argument('--runner-modules',type=Path,required=True);p.add_argument('--control-url',required=True);p.add_argument('--root-pub',type=Path,required=True);p.add_argument('--input-manifest',type=Path,required=True);a=p.parse_args()
    os.umask(0o077);need(os.environ.get('GITHUB_ACTIONS')=='true' and os.environ.get('GITHUB_REPOSITORY')=='18032010thanh-stack/jaxstory','authorized GitHub runtime only')
    temp=Path(os.environ['RUNNER_TEMP']).resolve();w=a.work.resolve();job=a.job.resolve();tool=a.tool.resolve();need(w.is_relative_to(temp) and w!=temp and job.is_relative_to(w) and job!=w,'ephemeral scene only')
    sys.path.insert(0,str(a.runner_modules.resolve()));import public_v11_runner as r
    sys.path.insert(0,str(tool.parent));import v1
    c=w/'controller';out=w/'output';c.mkdir(exist_ok=True,mode=0o700);out.mkdir(exist_ok=True,mode=0o700);log=c/'full-scene-production.log'
    j=v1.load_job(job,verify_tools=True);sp=j['spec'];need(sp['stage']=='V1.2' and sp.get('execution_policy')=='github_actions_only' and not sp.get('synthetic_fixture') and sp['resolution']==[720,1280] and sp.get('resolution_policy')=='family_four_owner_720_20270101','only real frozen owner 720 V1.2 scene')
    need(sp['v11_lock'] in j['files'] and r.digest(job/sp['v11_lock'])==j['files'][sp['v11_lock']],'current V1.1 lock missing')
    lo,hi=sp['output_ordinals'];state=v1.plan(job,deep=True);need(state['verified']==0 and state['missing']==[[lo,hi]],'clean whole scene required')
    man=a.input_manifest.resolve();need(man.is_relative_to(w) and man.is_file(),'exact external input-lock manifest missing')
    basis={'job_sha256':r.digest(job/'job.json'),'manifest_sha256':r.digest(man),'contract_sha256':j['style_state']['contract_sha256'],'v11_lock_sha256':j['files'][sp['v11_lock']],'output_ordinals':[lo,hi]}
    gate=r.wait_control(a.control_url,'full-scene-go',basis,maxwait=1800);need(gate['decision']=='render_entire_v12_scene' and gate['restore_verified'] is True and gate['output_ordinals']==[lo,hi],'whole scene not admitted')
    names={'capacity.json','capacity-readback.json','authorization-evidence.json','job-provider-readback.json'};need(set(gate['files'])==set(gate['sha256'])==names,'invalid provider packet')
    for n in sorted(names):
        x=gate['files'][n].encode('utf-8');need(hashlib.sha256(x).hexdigest()==gate['sha256'][n],'control bytes changed');(c/n).write_bytes(x)
    ctx=r.ctx();cap=r.read(c/'capacity.json');obs=r.read(c/'job-provider-readback.json');need(cap['repository']==ctx['repository'] and cap['workflow_commit']==ctx['workflow_commit'] and str(cap['run_id'])==ctx['run_id'] and str(cap['run_attempt'])==ctx['run_attempt'] and cap['max_free_parallel_jobs']==1 and cap['free_authorized'] is True,'capacity mismatch');need(obs['run_id']==int(ctx['run_id']) and obs['head_sha']==ctx['workflow_commit'] and obs['runner_name']==ctx['runner_name'] and obs['status']=='in_progress' and obs['labels']==['ubuntu-24.04'],'fresh provider mismatch')
    plan=c/'full-scene-runner-plan.json';r.run(log,[sys.executable,tool,'runner-partition',job,c/'capacity.json',plan,'--workers','1']);alloc=r.read(plan);need(alloc['shards']=={'shard-01':{'core':[[lo,hi]],'anchor':lo}},'partition not full scene')
    proof={'fixture_test_only':False,'provider':'github_actions','shard':'shard-01','plan_sha256':r.digest(plan),'repository':ctx['repository'],'workflow_commit':ctx['workflow_commit'],'run_id':int(ctx['run_id']),'run_attempt':int(ctx['run_attempt']),'job_id':int(obs['id']),'job_key':ctx['job'],'runner_name':ctx['runner_name'],'status':'in_progress','job_evidence':{'path':'job-provider-readback.json','sha256':r.digest(c/'job-provider-readback.json')}};r.record(c/'runner-proof.json',proof)
    aff=len(os.sched_getaffinity(0));q=Path('/sys/fs/cgroup/cpu.max');quota=aff
    if q.is_file():
        n,d=q.read_text().split()[:2]
        if n!='max':quota=max(1,int(n)//int(d))
    threads=max(1,min(4,aff,quota,os.cpu_count()or 1));r.record(c/'runner-cpu-evidence.json',{'cpu_count':os.cpu_count(),'affinity':aff,'quota_threads':quota,'used_threads':threads,'standard_free':True,'render_profile_unchanged':True})
    r.run(log,[sys.executable,tool,'render',job,'--threads',str(threads),'--runner-plan',plan,'--shard','shard-01','--runner-proof',c/'runner-proof.json']);r.run(log,[sys.executable,tool,'plan',job,'--deep']);receipt=r.read(job/'runner-receipt.json');need(set(receipt['frames'])=={str(k) for k in range(lo,hi+1)},'incomplete scene')
    r.record(out/'full-scene-public-receipt.json',{'context':ctx,**basis,'frame_count':hi-lo+1,'runner_receipt_sha256':r.digest(job/'runner-receipt.json'),'threads':threads,'status':'actual complete raw V1.2 scene; provider aggregate, picture, independent scene review pending'})
    reljob=job.relative_to(w);r.encrypt_checkpoint(w,out/'full-scene-private.enc',a.root_pub,'full-scene-private',lambda x:x.is_relative_to(reljob) or x.parts[0]=='controller')
if __name__=='__main__':main()
