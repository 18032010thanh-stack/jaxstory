"""Official same-job GitHub renderer blocks, no cross-run resume or optional encode.
Only public ciphertext plus digest metadata, exact official content-addressed store.
"""
from pathlib import Path
import hashlib,json,os,re,subprocess,sys,tarfile,time,zipfile,shutil,tempfile
TOP=Path(os.environ['A2_STOCK_OFFICIAL_PATH']).resolve()
sys.path.insert(0,str(TOP))
import v1
REPO='18032010thanh-stack/jaxstory'
SHA=re.compile(r'[0-9a-f]{64}')
COMMIT=re.compile(r'[a-f0-9]{40}')
SCOPE=os.environ.get('EP02_SCOPE','')
ROUTES={'setup':('s01-setup',0,50),'lot':('s01-lot',51,107),'driver':('s01-driver',108,146)}
assert SCOPE in ROUTES
SCENE,START,END=ROUTES[SCOPE]
FULL=(START,END)
BOUNDS=tuple((a,min(a+13,END))for a in range(START,END+1,14))
BLOCK_LAST=len(BOUNDS)
CERT_SHA='f234640d7474bb9c78788aada7d76a290276a859b40246308222cd33ebbd57ab'
PART_NAME=re.compile(r'^ep02-r18-s01-full1080-'+SCOPE+r'-motion-block-0[1-5]-ciphertext-only$')
KEYS={'block.tar.zst.cms','block-public-attestation.json'}
def must(x,e):
 if not x: raise ValueError(e)
def sha(f):return v1.digest(f)
def read(p):return json.loads(Path(p).read_text())
def write(p,state):v1.fresh(Path(p),state)
def cli(*a):
 return subprocess.check_output([str(x)for x in a],text=True,timeout=90)
def env():
 e=os.environ
 must(e.get('GITHUB_ACTIONS')=='true' and e.get('GITHUB_REPOSITORY')==REPO and e.get('RUNNER_OS')=='Linux' and e.get('GITHUB_JOB')=='ep02-native','standard approved GitHub job only')
 must(COMMIT.fullmatch(e.get('GITHUB_SHA','')) and e.get('GITHUB_RUN_ID','').isdigit() and e.get('GITHUB_RUN_ATTEMPT','').isdigit(),'actual live run context missing')
 return e
def exact_set(a,b):return set(range(a,b+1))
def frame_ranges(ns):return v1.ranges(ns)
def checkpoint_delta(root,store,current,prev,tar):
 """Use actual official scanner/checkpoint, enforce previous full object refs.
 Offline fixture test allowed; this helper creates no pixels, encryption, provider claims or uploads.
 """
 new_path=store/'snapshots'/f'{current}.json'
 earlier=read(store/'snapshots'/f'{prev}.json') if prev else None
 result=v1.checkpoint(root,store,current)
 new=read(new_path)
 allhash={r['sha256']:r['bytes']for r in new['files'].values()}
 prevhash={r['sha256']:r['bytes']for r in earlier['files'].values()} if earlier else {}
 must(all(SHA.fullmatch(h) and b>0 for h,b in allhash.items()),'untrusted checkpoint object ID')
 must(earlier is None or earlier['job_sha256']==new['job_sha256'],'incremental capsule job unexpectedly changed')
 must(set(prevhash)<=set(allhash) and all(allhash[h]==b for h,b in prevhash.items()),'formerly approved bytes not preserved')
 old_info={f:r for f,r in earlier['files'].items()}if earlier else {}
 must(all(new['files'].get(f)==r for f,r in old_info.items()),'previous root file refs changed')
 add={h:allhash[h]for h in sorted(set(allhash)-set(prevhash))}
 must(add,'empty delta forbidden')
 must(not tar.exists(),'refusing to overwrite checkpoint archive')
 with tarfile.open(tar,'x',format=tarfile.USTAR_FORMAT)as t:
  for h,size in add.items():
   f=store/'objects'/h
   must(not f.is_symlink() and f.stat().st_size==size and sha(f)==h,'delta object quality/size mismatch')
   t.add(f,arcname=f'objects/{h}',recursive=False)
  t.add(new_path,arcname=f'snapshots/{current}.json',recursive=False)
 return {**result,'unique_new_objects':add,'new_object_bytes':sum(add.values()),'expected_job_sha256':new['job_sha256'],
  'previous_snapshot_sha256':sha(store/'snapshots'/f'{prev}.json')if prev else None,'actual_snapshot_relative_path':f'snapshots/{current}.json'}
def durable_parent(proof):
 """Reproduce the exact clean-folder case before any render, no provider or pixels."""
 proof=Path(proof);must(proof.is_dir() and not proof.is_symlink(),'missing/private proof directory')
 d=proof/'durable'
 must(not d.is_symlink(),'durable path must not be symlink')
 d.mkdir(mode=0o700,parents=False,exist_ok=True)
 must(d.is_dir() and not d.is_symlink(),'durable root not real directory')
 return d
def block_output_dir(proof,out,n):
 d=durable_parent(proof);out=Path(out)
 must(out.parent==d and out.name==f'part-{n:02d}' and 1<=n<=BLOCK_LAST,'exact clean durable block directory required')
 must(not out.exists() and not out.is_symlink(),'durable block directory already present')
 out.mkdir(mode=0o700)
 return out
def preflight_paths(proof):
 d=durable_parent(proof);e=proof/'emergency'
 must(not e.is_symlink(),'emergency path cannot be symlink')
 e.mkdir(mode=0o700,exist_ok=True)
 for i in range(1,BLOCK_LAST+1):
  for path in (d/f'part-{i:02d}',d/f'readback-{i:02d}',e/f'part-{i:02d}',e/f'readback-{i:02d}'):
   must(not path.exists() and not path.is_symlink(),'unexpected already-populated future block path')
 # Exercise exact same create function on block-01 before any real source image, then remove
 # only the empty disposable probe. Actual production destination stays fresh.
 probe=block_output_dir(proof,d/'part-01',1);must(probe.is_dir(),'clean first block path could not be made');probe.rmdir()
 return d,e
def preflight(job,proof,cert):
 env();must(sha(cert)==CERT_SHA,'wrong public owner recovery cert')
 z=v1.load_job(job,verify_tools=True);s=z['spec']
 must(s.get('preview_only') is False and s.get('full_candidate_only') is True and s.get('production_trial_kind')=='ep02_s01_r18_full1080_coherent_candidate' and s['output_ordinals']==list(FULL),'mis-scoped preview preflight')
 plan=read(proof/'plan.json');must(plan['core']==[list(FULL)] and set(plan['shards'])=={'shard-01'},'wrong actual one-runner plan')
 d,e=preflight_paths(proof)
 must(shutil.disk_usage(d).free>=7_000_000_000,'not enough bounded private scratch for current coherent 1080 scope durable blocks')
 for command in ('zstd','openssl','gh'):must(shutil.which(command),f'missing required actual packaging runtime {command}')
 with tempfile.TemporaryDirectory(prefix='.pre-render-path-crypto-',dir=d)as tmp:
  t=Path(tmp);p=t/'probe.txt';p.write_bytes(b'bounded packaging preflight only, no production media')
  z=t/'probe.zst';c=t/'probe.cms'
  with z.open('xb')as w:subprocess.run(['zstd','-q','-1','-c',str(p)],stdout=w,check=True,timeout=10)
  subprocess.run(['openssl','cms','-encrypt','-binary','-aes-256-gcm','-in',str(z),'-outform','DER','-out',str(c),str(cert)],check=True,timeout=15)
  must(c.stat().st_size>z.stat().st_size>0,'actual bounded packaging crypto preflight failed')
 print('Actual clean durable/emergency dirs, source job, free scratch and crypto path verified before any picture.')
def seal_delta_tar(tar,zstd,cipher,cert):
 """Exact normal private capsule compression/encryption, production and offline path regression."""
 must(tar.is_file() and not zstd.exists() and not cipher.exists(),'unsafe raw capsule staging')
 with zstd.open('xb')as outf:
  subprocess.run(['zstd','-q','-T2','-1','-c',str(tar)],stdout=outf,check=True,timeout=180)
 tar.unlink()
 subprocess.run(['openssl','cms','-encrypt','-binary','-aes-256-gcm','-in',str(zstd),'-outform','DER','-out',str(cipher),str(cert)],check=True,timeout=180)
 cipher.chmod(0o600)
 return cipher
def prepare(n,job,proof,out,cert):
 e=env(); must(1<=n<=BLOCK_LAST,'invalid block ordinal')
 must(sha(cert)==CERT_SHA,'wrong public recovery cert')
 must(not out.is_relative_to(job) and not out.exists(),'surprising output directory')
 ctx=read(job/'runner-binding.json')['run'];b=read(job/'runner-binding.json')
 for k,v in {'repository':REPO,'job_key':e['GITHUB_JOB'],'run_id':int(e['GITHUB_RUN_ID']),
     'run_attempt':int(e['GITHUB_RUN_ATTEMPT']),'workflow_commit':e['GITHUB_SHA'],'runner_name':e['RUNNER_NAME']}.items():must(ctx[k]==v,'runner binding changed')
 p=read(proof/'plan.json');j=v1.load_job(job,verify_tools=True);spec=j['spec']
 must(spec['production_trial_kind']=='ep02_s01_r18_full1080_coherent_candidate' and spec['scene']==SCENE and spec.get('scope_key')==SCOPE and spec['output_ordinals']==list(FULL) and spec['resolution']==[1080,1920] and spec.get('preview_only') is False and spec.get('full_candidate_only') is True and spec['execution_policy']=='github_actions_only','mis-scoped producer attempt')
 must(p['core']==b['core']==[list(FULL)] and set(p['shards'])=={'shard-01'} and not b['fixture_test_only'] and b['job_sha256']==sha(job/'job.json') and b['plan_sha256']==sha(proof/'plan.json'),'incomplete/incorrect canonical whole motion basis')
 a,z=BOUNDS[n-1]
 actual,missing=v1.scan(job,j,deep=True)
 must(set(actual)==exact_set(START,z) and set(missing)==(exact_set(z+1,FULL[1]) if z<FULL[1] else set()),'actual exact block coverage not committed')
 result=job/'runner-receipt.json'
 if n==BLOCK_LAST:must(read(result)==v1.runners.seal(b,{i:v[1]for i,v in actual.items()}),'not exact full original runner receipt')
 else:must(not result.exists(),'unexpected full-worker seal for partial frames')
 name=f'ep02-r18-s01-full1080-{SCOPE}-motion-block-{n:02d}-ciphertext-only'; must(PART_NAME.fullmatch(name),'unexpected artifact name')
 sn=f'ep02-r18-s01-full1080-{SCOPE}-motion-raw-{n:02d}';last=f'ep02-r18-s01-full1080-{SCOPE}-motion-raw-{n-1:02d}'if n>1 else None
 store=proof/'durable-blocks-private-store'
 block_output_dir(proof,out,n); tar=out.parent/f'{sn}.tar';zstd=out.parent/f'{sn}.tar.zst'
 try:
  d=checkpoint_delta(job,store,sn,last,tar)
  cipher=seal_delta_tar(tar,zstd,out/'block.tar.zst.cms',cert)
  val={k:d[k]for k in ('snapshot','manifest_sha256','new_objects','verified','missing','previous_snapshot_sha256','expected_job_sha256','actual_snapshot_relative_path','new_object_bytes')}
  write(out/'block-public-attestation.json',{'artifact_name':name,'sha256_ciphertext':sha(cipher),'ciphertext_bytes':cipher.stat().st_size,
     'same_actual_single_runner_binding':ctx,'full_scene_range':list(FULL),'raw_block':[a,z],'verified_through':z,
     'actual_full_runner_receipt_sealed':n==BLOCK_LAST,'checkpoint_private_opaque':val,'no_stage_or_final_approval':True})
  must({x.name for x in out.iterdir()}==KEYS,'unsafe block artifact content')
 finally:
  for f in (tar,zstd):
   if f.exists():f.unlink()
 print(f'Exact official encrypted checkpoint prepared after own source frame range {a}:{z}; actual scope total {z-START+1}; GitHub readback still pending')
def readback(n,jobdir,package,aid):
 e=env();must(1<=n<=BLOCK_LAST and aid>0 and (jobdir/'job.json').is_file(),'invalid real checkpoint readback')
 host=f'repos/{REPO}/actions/artifacts/{aid}'; local=read(package/'block-public-attestation.json')
 must(local['artifact_name']==f'ep02-r18-s01-full1080-{SCOPE}-motion-block-{n:02d}-ciphertext-only','wrong approved block archive name')
 dest=package.parent/f'readback-{n:02d}';must(not dest.exists(),'existing independent readback evidence')
 dest.mkdir(mode=0o700);part=dest/'part.zip'
 for i in range(12):
  try:
   m=json.loads(cli('gh','api',host))
   must(m['id']==aid and not m['expired'] and m['name']==local['artifact_name'],'incorrect actual checkpoint artifact')
   must(m['workflow_run']['id']==int(e['GITHUB_RUN_ID']) and m['workflow_run']['head_sha']==e['GITHUB_SHA'],'wrong checkpoint run or revision')
   with part.open('wb')as p:
    subprocess.run(['gh','api',host+'/zip'],stdout=p,stderr=subprocess.DEVNULL,check=True,timeout=60)
   zipsha=sha(part);must(m['digest']=='sha256:'+zipsha and part.stat().st_size==m['size_in_bytes'],'actual independent archive ZIP digest/size mismatch')
   with zipfile.ZipFile(part)as z:
    must(len(z.namelist())==2 and set(z.namelist())==KEYS,'unexpected uploaded block entries')
    for k in KEYS:
     must(z.getinfo(k).file_size==(package/k).stat().st_size,'actual uploaded exact member size changed')
     with z.open(k)as f:must(hashlib.file_digest(f,'sha256').hexdigest()==sha(package/k),'actual uploaded exact payload changed')
   write(dest/'actual-durable-block-readback.json',{'id':aid,'archive_sha256':zipsha,'actual_run_id':int(e['GITHUB_RUN_ID']),
    'head':e['GITHUB_SHA'],'artifact':local['artifact_name'],'verified':local['checkpoint_private_opaque']['verified'],
    'sealed_full_motion':local['actual_full_runner_receipt_sealed'],'binding':local['same_actual_single_runner_binding']})
   part.unlink();print(f'Actual checked archive {aid} now durable, prior raw frames can be independently recovered privately.');return
  except (subprocess.SubprocessError,ValueError,KeyError,zipfile.BadZipFile,OSError):
   time.sleep(10)
 raise RuntimeError('GitHub block not externally verified; stop before the next render block, keep earlier acknowledged artifacts')
def final_receipts(job,proof,out):
 env()
 j=v1.load_job(job,verify_tools=True);b=read(job/'runner-binding.json');raw,miss=v1.scan(job,j,deep=True)
 must(set(raw)==exact_set(*FULL) and not miss and read(job/'runner-receipt.json')==v1.runners.seal(b,{n:q[1]for n,q in raw.items()}),'Final runner job not actually completed at exact coherent native scope frames')
 actual=[proof/'durable'/f'readback-{n:02d}'/'actual-durable-block-readback.json' for n in range(1,BLOCK_LAST+1)]
 digest={}
 for i,f in enumerate(actual):
  p=read(f)
  must(p['binding']==b['run'] and p['verified']==BOUNDS[i][1]-START+1 and bool(p['sealed_full_motion'])==(i==BLOCK_LAST-1),'Missing actual independent verified exact coherent scope block artifacts')
  digest[str(i+1)]=p
 must(not out.exists(),'final metadata output path existed')
 out.mkdir(mode=0o700)
 for path in ('job.json','runner-binding.json','runner-receipt.json'):
  v1.copy_verified(job/path,out/path,sha(job/path))
 for name in ('plan.json','runner-proof.json','job-provider-readback.json'):
  v1.copy_verified(proof/name,out/name,sha(proof/name))
 write(out/'same-scope-actual-durable-blocks.json',{'this_is_not_video_or_stage_approval':True,'require_actual_completed_GitHub_job_before_aggregate':True,'durable_blocks':digest})
def main():
 a,*p=sys.argv[1:]
 if a=='range':
  env();n=int(p[0]);must(len(p)==1 and 1<=n<=BLOCK_LAST,'invalid coherent block ordinal');lo,hi=BOUNDS[n-1];print(f'{lo}:{hi}')
 elif a=='preflight':preflight(*(Path(z).resolve()for z in p))
 elif a=='prepare':n,job,proof,out,cert=p;prepare(int(n),*(Path(z).resolve()for z in (job,proof,out,cert)))
 elif a=='readback': n,job,out,aid=p;readback(int(n),Path(job).resolve(),Path(out).resolve(),int(aid))
 elif a=='final-receipts':final_receipts(*(Path(z).resolve()for z in p))
 else:raise ValueError('Unknown offline-disabled workflow stage')
if __name__=='__main__':main()
