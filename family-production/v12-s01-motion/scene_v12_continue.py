"""Continue a completed provider-verified DIBS S01 V1.1 as the immutable basis of one actual V1.2 whole-scene render. No upstream controller reuse, source recreation, local rendering, or crypto substitution."""
import os,sys,zipfile,io,json,time,re,stat,shutil,urllib.request,urllib.error
from pathlib import Path
import public_v11_runner as r,transport_probe as c
REPO='18032010thanh-stack/jaxstory'; BRANCH='jax-family-four-dibs-20261231'; UP=53236002453; UPJOB=164860055192; NAT='e0c27949de3f5607c54268ee420fb9d3951e1e9c2950b4bcd853342ea4536ed7'; CONTRACT='952aa4972b233e5e08202f2522affed2e0dbe005a43801bd61097948fcd4d119'; DON='e5766d09982c71751077112b3d06b30d5300320b1da197bb0936e07208293006'; ART='0593c73e4cfed8a2af4e1d8a0cab327f11c074a4a453a211794c4310c9aac439'
def need(x,msg):
 if not x:raise RuntimeError(msg)
def pinned(f):
 g=r.read(f);need(g['schema']==1 and g['repository']==REPO and g['source_run_id']==UP and g['source_job_id']==UPJOB and g['source_artifact_id']>0,'unbound prior provider')
 for k in ('source_artifact_sha256','v11_job_sha256','v11_store_manifest_sha256','stock_v11_lock_sha256','closure_zip_sha256'):need(re.fullmatch('[0-9a-f]{64}',g[k]),'admission incomplete')
 need(0<g['closure_zip_bytes']<128*1024*1024,'closure zip size');return g
def validate_environment():
 e=r.ctx();need(os.environ.get('GITHUB_ACTIONS')=='true' and e['repository']==REPO and int(e['run_attempt'])==1 and os.environ.get('GITHUB_REF')=='refs/heads/'+BRANCH,'exact trusted GitHub job only');return e
def phase_key(a,w):
 g=pinned(a);e=validate_environment();w.mkdir(mode=0o700,parents=True,exist_ok=False);p=w/'public';p.mkdir(mode=0o700);fp=c.keygen(w/'private.pem',p/'runner-public.pem');ctx={**e,'challenge':os.urandom(32).hex(),'admission_sha256':r.digest(a),'package_sha256':g['closure_zip_sha256']};r.record(p/'context.json',{'context':ctx,'fingerprint':fp})
def gh(n):
 req=urllib.request.Request('https://api.github.com/repos/'+REPO+'/actions/'+n,headers={'Authorization':'Bearer '+os.environ['GITHUB_TOKEN'],'Accept':'application/vnd.github+json','User-Agent':'jax-native-continuation'})
 with urllib.request.urlopen(req,timeout=20)as resp:return json.load(resp)
def get(base,name,maxsize):
 req=urllib.request.Request(base+'/'+name+'?q='+str(time.time_ns()),headers={'Cache-Control':'no-cache','User-Agent':'jax-scene-follow'})
 with urllib.request.urlopen(req,timeout=30)as resp:x=resp.read(maxsize+1)
 need(len(x)<=maxsize,'payload bound');return x
def receive(a,k,w,base,tool,pub):
 g=pinned(a);e=validate_environment();t=r.read(k/'public/context.json')['context'];need(all(t[n]==v for n,v in e.items()),'new runner context mismatch');blob=gh('artifacts/'+str(g['source_artifact_id']));run=gh('runs/'+str(UP));j=gh('jobs/'+str(UPJOB))
 need(blob['id']==g['source_artifact_id'] and blob['workflow_run']['id']==UP and not blob['expired'] and blob['digest']=='sha256:'+g['source_artifact_sha256'] and blob['name']=='jax-dibs-s01-motion-720-input-lock-private-'+str(UP),'prior immutable archive ID, name or hash mismatch')
 need(run['id']==UP and run['head_branch']==BRANCH and run['status']=='completed'and run['conclusion']=='success' and j['id']==UPJOB and j['run_id']==UP and j['status']=='completed'and j['conclusion']=='success','prior V1.1 provider not complete')
 deadline=time.monotonic()+1800;mi=None
 while time.monotonic()<deadline:
  try:mi=json.loads(get(base,'input-manifest.json',524288));break
  except(OSError,ValueError):time.sleep(4)
 need(mi is not None and mi['context']==t and mi['package_sha256']==g['closure_zip_sha256'],'invalid fresh closure grant');chunks=mi['chunks'];need(1<=len(chunks)<=160,'too many chunks');parts=[]
 for i,z in enumerate(chunks):
  n=f'input-{i:03d}.enc';need(n==z['name'] and 0<z['bytes']<=2097152,'chunk scope');x=get(base,n,z['bytes']);need(len(x)==z['bytes']and c.digest(x)==z['sha256'],'chunk verification');parts.append(x)
 ciphertext=b''.join(parts);need(c.digest(ciphertext)==mi['ciphertext_sha256'],'bounded ciphertext');raw=c.decrypt(k/'private.pem',ciphertext,{**t,'direction':'scene-input'});need(len(raw)==g['closure_zip_bytes']and c.digest(raw)==g['closure_zip_sha256'],'different closure');(k/'private.pem').unlink();w.mkdir(mode=0o700,parents=True,exist_ok=False);ctrl=w/'controller';ctrl.mkdir(mode=0o700);(w/'output').mkdir(mode=0o700)
 with zipfile.ZipFile(io.BytesIO(raw))as z:
  li=z.infolist();need(2<len(li)<250 and sum(f.file_size for f in li)<300000000 and len({f.filename for f in li})==len(li),'store size');need({'store/snapshots/input-lock.json','v11-lock.json'}<set(z.namelist()),'missing inherited inputs')
  for f in li:
   n=f.filename;need((n in ('store/snapshots/input-lock.json','v11-lock.json')or re.fullmatch('store/objects/[a-f0-9]{64}',n))and stat.S_IFMT(f.external_attr>>16) in(0,stat.S_IFREG)and not f.is_dir(),'unexpected raw/controller/non-regular file')
   dest=w/n;dest.parent.mkdir(mode=0o700,exist_ok=True,parents=True);dest.write_bytes(z.read(f))
 man=w/'store/snapshots/input-lock.json';lock=w/'v11-lock.json';need(r.digest(man)==g['v11_store_manifest_sha256']and r.digest(lock)==g['stock_v11_lock_sha256'],'old lock or independent stage-lock digest mismatch')
 ms=r.read(man);need(ms['job_sha256']==g['v11_job_sha256']and ms['verified']==0 and ms['missing']==[[0,113]],'old frozen V1.1 manifest counts');objs={q['sha256']for q in ms['files'].values()};need({q.name for q in(w/'store/objects').iterdir()}==objs,'store payload differs from actual authorized manifest');lg=ctrl/'v12-stage.log';v11=w/'v11';r.run(lg,[sys.executable,tool,'restore',w/'store',v11,'input-lock',g['v11_store_manifest_sha256']]);sys.path.insert(0,str(tool.parent.resolve()));import v1
 old=v1.load_job(v11,verify_tools=True);sp=old['spec'];expected=dict(episode='family-four-dibs',scene='s01-house-rule',resolution=[720,1280],stage='V1.1',output_ordinals=[0,113]);need(all(sp[n]==v for n,v in expected.items())and old['files']['native.blend']==NAT and old['files']['contract.json']==CONTRACT and old['files']['donor-native.json']==DON and r.digest(v11/'job.json')==g['v11_job_sha256'],'original immutable episode lineage differs');ld=r.read(lock)
 st=v1.style.validate(v11,sp,r.read(v11/'source-clock.json'));need(ld['schema']==1 and ld['stage']=='V1.1'and ld['status']=='LOCKED' and ld['job_sha256']==g['v11_job_sha256'] and ld['fixed']==st['fixed']and ld['fixed_sha256']==st['fixed_sha256'] and len(ld['witness_sha256'])>=2 and set(md['output_ordinal']for md in ld['witness_metadata'])=={53,108},'not genuine stock V1.1 lock for this current job')
 dest=w/'scene';dest.mkdir(mode=0o700);exclude={'spec.json','native.blend','native.json','physical.json','qa-native-proof.json','root-native-proof.json'}
 for n,h in old['files'].items():
  if n in exclude:continue
  v1.copy_verified(v11/n,dest/n,h)
 v1.copy_verified(lock,dest/'v11-lock.json',g['stock_v11_lock_sha256']);art=Path(__file__).parent/'brighten_dibs_s01.py';need(r.digest(art)==ART,'unauthorized native art recipe');r.run(lg,['blender','--disable-autoexec','-b',v11/'native.blend','-t','4','--python-exit-code','3','--python',art,'--',dest,dest/'actual-art-proof.json'])
 sp=dict(sp);sp.update(stage='V1.2',attempt='global-five-s01-motion-r6-v12-bright-entire-scene',v11_lock='v11-lock.json');sp['dependencies']=sorted(set(sp['dependencies'])|{'v11-lock.json','actual-art-proof.json'});r.record(dest/'spec.json',sp)
 r.run(lg,[sys.executable,tool,'style-collect',dest,dest/'native.json','--threads','4']);sn=r.read(dest/'native.json');d=r.read(dest/'actual-art-proof.json');need(sn['native_sha256']==d['output_sha256']==r.digest(dest/'native.blend') and sn['frame_range']==[0,113],'V1.2 capture does not match new full scene');out=w/'output'
 r.record(out/'v12-prep-public.json',{'context':e,'source_artifact_id':g['source_artifact_id'],'v11_lock_sha256':r.digest(lock),'job_sha256':g['v11_job_sha256'],'native_sha256':sn['native_sha256'],'snapshot_sha256':r.digest(dest/'native.json'),'frames':114,'status':'full V1.2 native captured; explicit root/producer/independent QA pending'})
 r.encrypt_checkpoint(w,out/'v12-prep-private.enc',pub,'v12-prep-private',lambda p:p.parts[0]=='scene')
def phase_init(w,base,tool,pub):
 validate_environment();dest=w/'scene';ct=w/'controller';o=w/'output';basis={'native_sha256':r.digest(dest/'native.blend'),'snapshot_sha256':r.digest(dest/'native.json'),'v11_lock_sha256':r.digest(dest/'v11-lock.json')};g=r.wait_control(base,'v12-preflight-approved',basis,maxwait=1800);need(g['decision']=='freeze_exact_v12_after_three_role_physical_review'and set(g['files'])==set(g['sha256'])=={'physical.json','root-native-proof.json','qa-native-proof.json'},'wrong three-role gate')
 for n,st in g['files'].items():
  raw=st.encode();need(c.digest(raw)==g['sha256'][n]and len(raw)<=1500000,'current QA bytes invalid');(dest/n).write_bytes(raw)
 lg=ct/'v12-stage.log';r.run(lg,[sys.executable,tool,'init',dest]);r.run(lg,[sys.executable,tool,'checkpoint',dest,w/'v12-store','v12-input']);m=w/'v12-store/snapshots/v12-input.json';r.run(lg,[sys.executable,tool,'restore',w/'v12-store',w/'restored','v12-input',r.digest(m)]);r.run(lg,[sys.executable,tool,'plan',w/'restored','--deep'])
 r.record(o/'v12-input-public.json',{'context':r.ctx(),'manifest_sha256':r.digest(m),'job_sha256':r.digest(dest/'job.json'),'v11_lock_sha256':basis['v11_lock_sha256'],'frames':114,'status':'frozen and clean-restored; external readback required before whole scene'})
 r.encrypt_checkpoint(w,o/'v12-input-private.enc',pub,'v12-input-private',lambda p:p.parts[0]=='v12-store')
if __name__=='__main__':
 os.umask(0o077);cmd=sys.argv[1];a=sys.argv[2:]
 if cmd=='key':phase_key(Path(a[0]),Path(a[1]))
 elif cmd=='prepare':receive(*[Path(a[i])if i!=3 else a[i] for i in range(6)])
 elif cmd=='freeze':phase_init(Path(a[0]),a[1],Path(a[2]),Path(a[3]))
 else:raise ValueError('unknown production command')
