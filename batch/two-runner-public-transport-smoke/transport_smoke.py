"""Inert until Root activation. Public primitive-only current GitHub job transport."""
import hashlib,io,json,os,re,subprocess,sys,tarfile,time,zipfile
from pathlib import Path
WS=Path.cwd().resolve();HERE=Path(__file__).resolve().parent
V1=WS/'production-v1-system';sys.path.insert(0,str(V1))
import v1
REPO='18032010thanh-stack/jaxstory'
W='3a3699fede580e09723d8678e2655eff0a29d87a6eeaedf7f38f33c57d98da4b'
G='684db5545c178356e17bc5ff816e7f5204aca3a7f57744adf71defadd19c0abb'
FIX='0875540df4ec5fbb3075fde5c6886ccf65457218c80c68b70be0c136f96dd5e5'
N=16; snapshot='frozen-public-fixture'
HEX=re.compile(r'[a-f0-9]{64}')
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def js(p):return json.loads(Path(p).read_text())
def write(p,d):Path(p).write_text(json.dumps(d,indent=2,sort_keys=True)+'\n')
def cmd(*a,binary=False):
 return subprocess.check_output([str(z)for z in a],text=not binary,timeout=480)
def cli(*a):
 return json.loads(cmd(sys.executable,V1/'v1.py',*a))
def ref(p):return dict(path=p.name,sha256=sha(p))
def rootdir(e,action):
 x=Path(e['RUNNER_TEMP'],f"synthetic-transport-{e['GITHUB_JOB']}").resolve()
 x.mkdir(mode=0o700,exist_ok=True)
 return x
def context(j):
 return {n:j[n]for n in ('id','name','head_sha','run_id','runner_name','status','started_at','labels')}
def api(*p):return json.loads(cmd('gh','api',*p))
def live(e,requested):
 run=int(e['GITHUB_RUN_ID']);attempt=int(e['GITHUB_RUN_ATTEMPT'])
 rr=api(f'repos/{REPO}/actions/runs/{run}')
 assert rr['id']==run and rr['run_attempt']==attempt and rr['head_sha']==e['GITHUB_SHA'] and not rr['repository']['private']
 jobs=api(f'repos/{REPO}/actions/runs/{run}/attempts/{attempt}/jobs?per_page=100')['jobs']
 j={n:[x for x in jobs if x['name']==n and x['run_id']==run and x['head_sha']==e['GITHUB_SHA']
       and x['runner_name'] and x['status']=='in_progress' and 'ubuntu-24.04' in x['labels']]
    for n in requested}
 require= all(len(x)==1 for x in j.values())
 if not require:return {}
 result={n:context(x[0])for n,x in j.items()}
 unique={x['id']for x in result.values()};runners={x['runner_name']for x in result.values()}
 assert len(unique)==len(runners)==len(requested)
 if e['GITHUB_JOB']in result:assert result[e['GITHUB_JOB']]['runner_name']==e['RUNNER_NAME']
 return result
def artifact(e,root,basename,exact,timeout=130):
 """Authenticated actual current-run archive. Poll indexing, never use remote paths."""
 run=int(e['GITHUB_RUN_ID']);attempt=int(e['GITHUB_RUN_ATTEMPT'])
 name=f'{basename}-{run}-{attempt}'; t0=time.monotonic();err=None
 while time.monotonic()-t0<timeout:
  try:
   records=api(f'repos/{REPO}/actions/runs/{run}/artifacts?per_page=100')['artifacts']
   sel=[x for x in records if x['name']==name and not x['expired']]
   if len(sel)!=1:raise ValueError('awaiting one exact indexed artifact')
   d=sel[0];w=d['workflow_run']
   if w['id']!=run or w['head_sha']!=e['GITHUB_SHA'] or not 0<d['size_in_bytes']<30_000_000:
    raise ValueError('actual archive metadata does not match current trusted run')
   expected=d['digest'].removeprefix('sha256:')
   if not HEX.fullmatch(expected):raise ValueError('missing archive sha')
   blob=cmd('gh','api',f'repos/{REPO}/actions/artifacts/{d["id"]}/zip',binary=True)
   if len(blob)!=d['size_in_bytes'] or hashlib.sha256(blob).hexdigest()!=expected:
    raise ValueError('actual ZIP size/digest mismatch')
   with zipfile.ZipFile(io.BytesIO(blob))as z:
    if set(z.namelist())!=set(exact) or len(z.namelist())!=len(exact):raise ValueError('unexpected or repeated ZIP member')
    if any(z.getinfo(n).file_size>25_000_000 for n in exact):raise ValueError('synthetic transport member too big')
    parts={n:z.read(n)for n in exact}
   dest=root/f'verified-{name}';dest.mkdir(exist_ok=False,mode=0o700)
   (dest/'repo-readback.zip').write_bytes(blob)
   for n,data in parts.items():(dest/n).write_bytes(data)
   return dest,{'artifact_id':d['id'],'archive_sha256':expected,'name':name,'wait_readback_seconds':round(time.monotonic()-t0,5)}
  except (subprocess.CalledProcessError, KeyError, ValueError)as exc:
   err=type(exc).__name__;time.sleep(5)
 raise RuntimeError(f'Exact current-run synthetic artifact unavailable within {timeout}s. Latest category {err}. No fallback.')
def public_cert(e,root):
 who=live(e,['receiver'])['receiver']
 cert=root/'cert-public-only';cert.mkdir(mode=0o700)
 private=root/'receiver-key.pem'
 cmd('openssl','req','-x509','-newkey','rsa:3072','-nodes','-sha256','-days','1',
     '-subj','/CN=Jax public fixture one-run receiver','-keyout',private,'-out',cert/'recipient.pem')
 os.chmod(private,0o600)
 write(cert/'recipient.json',{'run_id':int(e['GITHUB_RUN_ID']),'run_attempt':int(e['GITHUB_RUN_ATTEMPT']),
  'workflow_sha':e['GITHUB_SHA'],'actual_receiver':who,'cert_sha256':sha(cert/'recipient.pem'),'scope':'synthetic one-use transport'})
 assert {p.name for p in cert.iterdir()}=={'recipient.pem','recipient.json'}
def source_job(root):
 job=root/'job';job.mkdir(mode=0o700)
 source=root/'fixture-test-color.mp4'
 fixture=HERE/'ab_synthetic_fixture.py'
 assert sha(fixture)==FIX
 cmd('ffmpeg','-v','error','-f','lavfi','-i','testsrc2=size=96x160:rate=60','-frames:v',str(N*2),'-c:v','libx264','-threads','1','-pix_fmt','yuv420p',source)
 cli('source',source,job/'source-clock.json')
 cmd('blender','-b','--disable-autoexec','-t','2','--python-exit-code','1','--python',fixture,'--',job/'fixture.blend')
 write(job/'spec.json',{'schema':1,'episode':'synthetic','scene':'two-standard-transport','attempt':'one-public-fixture','backend':'fixture-cpu',
  'source_clock':'source-clock.json','native_blend':'fixture.blend','dependencies':[],'output_ordinals':[0,N-1],
  'blender_first_frame':5,'resolution':[96,160],'engine':'CYCLES','synthetic_fixture':True})
 assert cli('init',job)['job_sha256']==sha(job/'job.json')
 return job
def plan(e,root,job,peer_state):
 exact=root/'exact'; exact.mkdir()
 note=exact/'actual-two-jobs.json';write(note,peer_state)
 approval=exact/'synthetic-test-scope.json'
 write(approval,{'workflow_commit':e['GITHUB_SHA'],'trigger_scope':'Root workflow branch of public primitive synthetic test only','cap':2,'no_raw_production_asset_or_scene_approval':True})
 cap=exact/'capacity.json'
 write(cap,{'schema':1,'fixture_test_only':True,'backend':'github_actions','free_authorized':True,'capacity_verified':True,'max_free_parallel_jobs':2,
   'checked_at_utc':peer_state['publisher']['started_at'],'root_id':'dot-root','repository':REPO,'workflow_commit':e['GITHUB_SHA'],
   'run_id':int(e['GITHUB_RUN_ID']),'run_attempt':int(e['GITHUB_RUN_ATTEMPT']),'provider_capacity_evidence':ref(note),'authorization_evidence':ref(approval)})
 r=cli('runner-partition',job,cap,exact/'plan.json','--workers',2,'--only','0:15')
 assert r['shards']=={'shard-01':{'core':[[0,7]],'anchor':0},'shard-02':{'core':[[8,15]],'anchor':0}}
 s=cli('checkpoint',job,exact/'store',snapshot)
 assert s['verified']==0 and s['missing']==[[0,15]]
 write(exact/'transport-basis.json',{'native_sha256':sha(job/'fixture.blend'),'job_sha256':sha(job/'job.json'),
  'plan_sha256':sha(exact/'plan.json'),'manifest_sha256':s['manifest_sha256'],'run_id':int(e['GITHUB_RUN_ID']),'run_attempt':int(e['GITHUB_RUN_ATTEMPT']),'workflow_sha':e['GITHUB_SHA']})
 return exact
def allow_tar(name):
 regular={'actual-two-jobs.json','synthetic-test-scope.json','capacity.json','plan.json','transport-basis.json',f'store/snapshots/{snapshot}.json'}
 return name in regular or bool(re.fullmatch(r'store/objects/[0-9a-f]{64}',name))
def pack(exact,payload):
 eligible=[x for x in exact.rglob('*')if x.is_file() and allow_tar(x.relative_to(exact).as_posix())]
 assert len(eligible)==10
 with tarfile.open(payload,'w',format=tarfile.USTAR_FORMAT)as t:
  for f in sorted(eligible):
   n=f.relative_to(exact).as_posix()
   assert not f.is_symlink() and 0<f.stat().st_size<20_000_000
   t.add(f,arcname=n,recursive=False)
def unpack(blob,dest):
 dest.mkdir(mode=0o700)
 seen=set();total=0
 with tarfile.open(blob,'r:')as t:
  for m in t:
   n=m.name
   assert m.isreg() and allow_tar(n) and n not in seen and 0<m.size<20_000_000
   seen.add(n);total+=m.size
   assert total<25_000_000
   q=dest/n;q.parent.mkdir(exist_ok=True,parents=True)
   data=t.extractfile(m).read(m.size+1)
   assert len(data)==m.size;q.write_bytes(data)
 assert len(seen)==10
def publisher_carrier(e,root):
 job=source_job(root)
 received,rd=artifact(e,root,'synthetic-public-receiver',('recipient.pem','recipient.json'))
 both=live(e,['publisher','receiver']);assert both
 claim=js(received/'recipient.json')
 assert claim['run_id']==int(e['GITHUB_RUN_ID']) and claim['run_attempt']==int(e['GITHUB_RUN_ATTEMPT']) and claim['workflow_sha']==e['GITHUB_SHA']
 assert claim['actual_receiver']['id']==both['receiver']['id'] and claim['actual_receiver']['runner_name']==both['receiver']['runner_name']
 cert=received/'recipient.pem';assert sha(cert)==claim['cert_sha256']
 cmd('openssl','x509','-in',cert,'-checkend','300','-noout')
 exact=plan(e,root,job,both);plain=root/'fixture-only-cipher-input.tar';pack(exact,plain)
 out=root/'cipher-public-only';out.mkdir(mode=0o700)
 cipher=out/'fixture.cms'
 cmd('openssl','cms','-encrypt','-binary','-aes-256-gcm','-in',plain,'-outform','DER','-out',cipher,cert)
 write(out/'cipher-envelope.json',{'fixture_only':True,'current':js(exact/'transport-basis.json'),'ciphertext_sha256':sha(cipher),
  'known_synthetic_plain_tar_sha256':sha(plain),'recipient_readback':rd,'recipient_cert_sha256':sha(cert)})
def receive(e,root):
 z,rd=artifact(e,root,'synthetic-cipher',('fixture.cms','cipher-envelope.json'))
 proof=js(z/'cipher-envelope.json');basis=proof['current'];assert proof['fixture_only'] and basis['workflow_sha']==e['GITHUB_SHA']
 assert basis['run_id']==int(e['GITHUB_RUN_ID']) and basis['run_attempt']==int(e['GITHUB_RUN_ATTEMPT'])
 assert proof['recipient_cert_sha256']==sha(root/'cert-public-only/recipient.pem') and sha(z/'fixture.cms')==proof['ciphertext_sha256']
 plain=root/'recovered-public-fixture.tar'
 started=time.monotonic()
 cmd('openssl','cms','-decrypt','-binary','-inform','DER','-in',z/'fixture.cms','-recip',root/'cert-public-only/recipient.pem',
     '-inkey',root/'receiver-key.pem','-out',plain)
 assert sha(plain)==proof['known_synthetic_plain_tar_sha256']
 (root/'receiver-key.pem').unlink()
 exact=root/'exact';unpack(plain,exact)
 b=js(exact/'transport-basis.json');assert b==basis
 job=root/'job';rr=cli('restore',exact/'store',job,snapshot,b['manifest_sha256'])
 assert rr['job_sha256']==b['job_sha256']==sha(job/'job.json') and rr['missing']==[[0,15]] and sha(job/'fixture.blend')==b['native_sha256']
 write(root/'actual-transport-readback.json',{**rd,'exact_restore_seconds':round(time.monotonic()-started,5),'verified_archive_envelope':proof})
def worker(e,root):
 role=e['GITHUB_JOB']; shard={'publisher':'shard-01','receiver':'shard-02'}[role]; exact=root/'exact';job=root/'job'
 if role=='publisher':
  z,rd=artifact(e,root,'synthetic-cipher',('fixture.cms','cipher-envelope.json'))
  assert sha(z/'fixture.cms')==sha(root/'cipher-public-only/fixture.cms')
  assert sha(z/'cipher-envelope.json')==sha(root/'cipher-public-only/cipher-envelope.json')
  write(root/'actual-transport-readback.json',rd)
 # A peer may finish rendering before the other worker records its own job.
 # The archived capacity locked both live identities; verify the current local
 # active job again without requiring peer live now.
 own=live(e,[role])[role];assert own['id']==js(exact/'actual-two-jobs.json')[role]['id']
 basis=js(exact/'transport-basis.json')
 assert sha(job/'job.json')==basis['job_sha256'] and sha(job/'fixture.blend')==basis['native_sha256'] and sha(exact/'plan.json')==basis['plan_sha256']
 proof=root/'actual-job-proof.json';actual=root/'real-own-active-provider.json';write(actual,own)
 write(proof,{'fixture_test_only':True,'shard':shard,'plan_sha256':basis['plan_sha256'],'repository':REPO,'workflow_commit':e['GITHUB_SHA'],
  'run_id':int(e['GITHUB_RUN_ID']),'run_attempt':int(e['GITHUB_RUN_ATTEMPT']),'provider':'github_actions','job_id':own['id'],'job_key':role,
  'runner_name':own['runner_name'],'status':'in_progress','job_evidence':ref(actual)})
 rr=cli('render',job,'--runner-plan',exact/'plan.json','--shard',shard,'--runner-proof',proof,'--threads','2')
 actual_rows,_=v1.scan(job,v1.load_job(job),deep=True)
 assert set(actual_rows)==(set(range(8))if role=='publisher' else {0,*range(8,16)})
 assert js(job/'runner-receipt.json')==v1.runners.seal(js(job/'runner-binding.json'),{n:r[1]for n,r in actual_rows.items()})
 dest=root/'safe-real-raw';dest.mkdir()
 for p in [proof,actual,root/'actual-transport-readback.json',exact/'plan.json',job/'runner-binding.json',job/'runner-receipt.json']:
  v1.copy_verified(p,dest/p.name,sha(p))
 for n,(f,r) in actual_rows.items():
  v1.copy_verified(f,dest/f.relative_to(job),r['file_sha256'])
 for f in {p.parent/'receipt.json' for p,_ in actual_rows.values()}:
  v1.copy_verified(f,dest/f.relative_to(job),sha(f))
 write(dest/'actual-safe-frame-worker.json',{'synthetic_only':True,'actual_worker_frames':len(actual_rows),'official_stock_render':rr,'job_sha256':basis['job_sha256'],'scope':shard,'completed_provider_required':True})
 if role=='publisher':
  safe=root/'public-synthetic-root-only';safe.mkdir()
  for name in ('plan.json','transport-basis.json'):
   v1.copy_verified(exact/name,safe/name,sha(exact/name))
  sdir=exact/'store'
  for f in sdir.rglob('*'):
   if f.is_file() and allow_tar(f'store/{f.relative_to(sdir).as_posix()}'):
    v1.copy_verified(f,safe/'store'/f.relative_to(sdir),sha(f))
 print('Verified actual physical fixture raw only',role,rr['rendered'],rr['seconds'],flush=True)
def main():
 os.umask(0o077)
 e=os.environ
 assert (e.get('GITHUB_ACTIONS'),e.get('GITHUB_REPOSITORY'),e.get('RUNNER_OS'))==('true',REPO,'Linux')
 assert e['GITHUB_JOB']in {'publisher','receiver'} and re.fullmatch(r'[0-9a-f]{40}',e['GITHUB_SHA'])
 assert sha(V1/'blender_worker.py')==W and sha(V1/'v1.py')==G
 x=rootdir(e,sys.argv[1])
 funcs={'recipient':('receiver',public_cert),'carrier':('publisher',publisher_carrier),'restore':('receiver',receive),
        'render-publisher':('publisher',worker),'render-receiver':('receiver',worker)}
 role,fn=funcs[sys.argv[1]];assert role==e['GITHUB_JOB'];fn(e,x)
if __name__=='__main__':main()
