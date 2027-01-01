"""Single-slot, public-code/native-private V1.1 runner. Only actual authorized GitHub executes render."""
from pathlib import Path
import os,sys,json,time,hashlib,subprocess,urllib.request,zipfile,shutil,re
import transport_probe as crypt
def require(ok,msg):
    if not ok:raise RuntimeError(msg)
def read(p):return json.loads(Path(p).read_bytes())
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def record(p,o):Path(p).write_bytes(crypt.canonical(o))
def run(log,args):
    with Path(log).open('ab') as f:r=subprocess.run([str(x) for x in args],stdout=f,stderr=subprocess.STDOUT)
    require(r.returncode==0,'private native step failed; inspect encrypted diagnostics')
def ctx():
    e=crypt.envctx()
    return {**e,'runner_name':os.environ['RUNNER_NAME']}
def fetch(url):
    q=urllib.request.Request(url+'?nonce='+str(time.time_ns()),headers={'Cache-Control':'no-cache','User-Agent':'jax-runner-public-control'})
    with urllib.request.urlopen(q,timeout=12) as res:return res.read(4_000_000)
def wait_control(url,phase,expected,maxwait=900):
    until=time.monotonic()+maxwait
    while time.monotonic()<until:
        try:
            raw=fetch(url+'/'+phase+'.json')
            bundle=json.loads(raw)
            require(bundle['context']==ctx() and bundle['phase']==phase and bundle['basis']==expected,'stale control')
            return bundle
        except Exception:time.sleep(5)
    raise RuntimeError('root decision absent or stale')
def encrypt_checkpoint(src,dest,pub,phase,include):
    src,dest=Path(src),Path(dest);zpath=dest.with_suffix('.zip')
    with zipfile.ZipFile(zpath,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=1) as z:
        for p in sorted(src.rglob('*')):
            if p.is_file() and not p.is_symlink() and include(p.relative_to(src)):z.write(p,p.relative_to(src).as_posix())
    try:dest.write_bytes(crypt.encrypt(pub,zpath.read_bytes(),{**ctx(),'direction':phase}))
    finally:zpath.unlink(missing_ok=True)
def prep_bundle(stage,pub,output):
    s=Path(stage);job=s/'S01';out=Path(output);out.mkdir(mode=0o700,parents=True,exist_ok=True)
    native=read(job/'native.json');donor=read(job/'donor.json');spec=read(job/'spec.json')
    native_sha=digest(job/'native.blend');snapshot_sha=digest(job/'native.json')
    require(native['native_sha256']==native_sha and native['frame_range']==[0,190] and len(native['frames'])==191,'current exact native mismatch')
    require(spec['output_ordinals']==[0,190] and len(set(['spec.json',spec['source_clock'],spec['native_blend'],*spec['dependencies']]))==3+len(spec['dependencies']),'input closure mismatch')
    sem=lambda a:crypt.digest(crypt.canonical({k:v for k,v in a.items() if k!='native_sha256'}))
    record(out/'preflight-public.json',{'context':ctx(),'native_sha256':native_sha,'snapshot_sha256':snapshot_sha,'semantic_snapshot_sha256':sem(native),'semantic_donor_sha256':sem(donor),'frames':191,'camera_count':len(native['cameras']),'status':'actual native preflight, no render approval or picture'})
    encrypt_checkpoint(s,out/'prep-private.enc',pub,'prep-private',lambda p:p.parts[0]=='S01' or p.name=='producer-review-PROPOSAL.json')
def apply_init(stage,pub,output,url,tool):
    w=Path(stage);job=w/'S01';out=Path(output);c=w/'controller';c.mkdir(exist_ok=False,mode=0o700)
    expect={'native_sha256':digest(job/'native.blend'),'snapshot_sha256':digest(job/'native.json')}
    b=wait_control(url,'preflight-approved',expect)
    require(b['decision']=='native_physical_preflight_pass_for_v11_only','preflight not approved')
    for rel,body in b['files'].items():
        require(re.fullmatch(r'[a-zA-Z0-9_.-]+',rel),'invalid control file')
        if rel in {'physical.json','producer-native-proof.json','root-native-proof.json','qa-native-proof.json'}:p=job/rel
        else:p=c/rel
        actual=body.encode('utf-8');require(crypt.digest(actual)==b['sha256'][rel],'control bytes changed');p.write_bytes(actual)
    spec=read(job/'spec.json')
    require(all((job/n).is_file() for n in ['physical.json','producer-native-proof.json','root-native-proof.json','qa-native-proof.json']),'all 3 fresh actual role proofs required')
    for name in ['physical.json','producer-native-proof.json','root-native-proof.json','qa-native-proof.json']:
        if name not in spec['dependencies']:spec['dependencies'].append(name)
    spec['dependencies']=sorted(set(spec['dependencies']));record(job/'spec.json',spec)
    capacity=read(c/'capacity.json');e=ctx()
    require(capacity['repository']==e['repository'] and capacity['workflow_commit']==e['workflow_commit'] and str(capacity['run_id'])==e['run_id'] and str(capacity['run_attempt'])==e['run_attempt'] and capacity['max_free_parallel_jobs']==1 and capacity['free_authorized'] is True,'invalid capacity')
    pr=read(c/'job-provider-readback.json')
    require(pr['run_id']==int(e['run_id']) and pr['runner_name']==e['runner_name'] and pr['status']=='in_progress' and int(pr['id'])>0,'wrong live job')
    run(c/'private-stage.log',[sys.executable,tool,'init',job])
    run(c/'private-stage.log',[sys.executable,tool,'checkpoint',job,w/'store','input-lock'])
    receipt={'context':ctx(),'job_sha256':digest(job/'job.json'),'manifest_sha256':digest(w/'store/snapshots/input-lock.json'),'decision':'current frozen input, no rendered frames'}
    record(out/'input-lock-public.json',receipt)
    encrypt_checkpoint(w,out/'input-lock-private.enc',pub,'input-lock-private',lambda p:p.parts[0] in {'store','controller'})
def render(stage,pub,output,url,tool):
    w=Path(stage);job=w/'S01';c=w/'controller';out=Path(output);expect={'job_sha256':digest(job/'job.json'),'manifest_sha256':digest(w/'store/snapshots/input-lock.json')}
    b=wait_control(url,'render-go',expect)
    require(b['decision']=='render_v11_witness_only' and b['witness_ordinals']==[27,70,100,136,190] and b['restore_verified'] is True,'invalid/missing actual root go')
    plan=c/'runner-plan.json'
    run(c/'private-stage.log',[sys.executable,tool,'runner-partition',job,c/'capacity.json',plan,'--workers','1','--only','27:27','--only','70:70','--only','100:100','--only','136:136','--only','190:190'])
    e=ctx();pr=read(c/'job-provider-readback.json')
    proof={'fixture_test_only':False,'provider':'github_actions','shard':'shard-01','plan_sha256':digest(plan),'repository':e['repository'],'workflow_commit':e['workflow_commit'],'run_id':int(e['run_id']),'run_attempt':int(e['run_attempt']),'job_id':int(pr['id']),'job_key':e['job'],'runner_name':e['runner_name'],'status':'in_progress','job_evidence':{'path':'job-provider-readback.json','sha256':digest(c/'job-provider-readback.json')}}
    record(c/'runner-proof.json',proof)
    # Standard public ubuntu-24.04 has at most 4 vCPUs. Respect actual VM availability and quota.
    affinity=len(os.sched_getaffinity(0)) if hasattr(os,'sched_getaffinity') else (os.cpu_count() or 1)
    quota=Path('/sys/fs/cgroup/cpu.max')
    quota_threads=affinity
    if quota.is_file():
        q,p=quota.read_text().split()[:2]
        if q!='max':quota_threads=max(1,int(q)//int(p))
    threads=max(1,min(4,affinity,quota_threads,os.cpu_count() or 1))
    record(c/'runner-cpu-evidence.json',{'cpu_count':os.cpu_count(),'affinity':affinity,'quota_threads':quota_threads,'used_threads':threads,'standard_free':True,'source_native_quality_unchanged':True})
    run(c/'private-stage.log',[sys.executable,tool,'render',job,'--threads',str(threads),'--runner-plan',plan,'--shard','shard-01','--runner-proof',c/'runner-proof.json'])
    run(c/'private-stage.log',[sys.executable,tool,'plan',job,'--deep'])
    receipt=read(job/'runner-receipt.json')
    record(out/'witness-public-receipt.json',{'context':ctx(),'job_sha256':digest(job/'job.json'),'runner_receipt_sha256':digest(job/'runner-receipt.json'),'frame_ordinals':[27,70,100,136,190],'status':'actual rendered native witness data, QA pending'})
    encrypt_checkpoint(w,out/'witness-private.enc',pub,'witness-private',lambda p:p.parts[0] in {'S01','controller'})
def failure(stage,pub,output):
    w=Path(stage);out=Path(output);out.mkdir(mode=0o700,parents=True,exist_ok=True)
    if w.exists():
        paths=[p for p in w.rglob('*') if p.is_file() and not p.is_symlink() and
                (p.name.endswith(('.log','.private-log','.local-log')))]
        selected={p.relative_to(w) for p in paths if p.stat().st_size<=8*1024*1024}
        encrypt_checkpoint(w,out/'failure-private.enc',pub,'failure-private',lambda p:p in selected)
    record(out/'failure-public.json',{'context':ctx(),'status':'failed stage; detailed diagnostic private','render_approval':False})
def main():
    op=sys.argv[1]
    if op=='prep-bundle':prep_bundle(*sys.argv[2:])
    elif op=='init':apply_init(*sys.argv[2:])
    elif op=='render':render(*sys.argv[2:])
    elif op=='failure':failure(*sys.argv[2:])
    else:raise ValueError('unsupported action')
if __name__=='__main__':main()

