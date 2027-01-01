"""Official same-host zero-pixel checkpoint and live raw artifact readback.
No private recipient key and no media rerender, no fallback to a local copy.
"""
from pathlib import Path
import hashlib,json,os,re,subprocess,sys,time,zipfile

REPO="18032010thanh-stack/jaxstory"
JOB="ep01-strength-r17-style"
CPP="ep01-r17-source-look-s01-prerender-ciphertext-only"
RAW="ep01-r17-source-look-s01-four-official-png-receipts-NOT-FINAL"
COMPLETED="ep01-r17-source-look-s01-completed-four-ciphertext-only"
DONE_SLUG="ep01-r17-source-look-completed-four"
CERT="f234640d7474bb9c78788aada7d76a290276a859b40246308222cd33ebbd57ab"
FRAMES=(25,63,90,136)
SHA=re.compile(r"[0-9a-f]{64}")
SLUG="ep01-r17-source-look-native-zero-pixels"
def need(ok,why):
 if not ok:raise ValueError(why)
def h(p):
 need(p.is_file() and not p.is_symlink(),"not a regular safe evidence file")
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def r(p):return json.loads(p.read_bytes())
def environment():
 e=os.environ
 need(e.get('GITHUB_ACTIONS')=='true' and e.get('RUNNER_ENVIRONMENT')=='github-hosted' and e.get('GITHUB_REPOSITORY')==REPO and e.get('GITHUB_JOB')==JOB,'actual approved standard GitHub provider only')
 need(e.get('GITHUB_RUN_ID','').isdigit() and re.fullmatch(r'[0-9a-f]{40}',e.get('GITHUB_SHA','')),'actual source run missing')
 return e
def seal(j,p):
 e=environment()
 need(j.name=='native' and p.name=='ep01-r17-provider-proof' and p.parent==j.parent.parent and not p.is_relative_to(j) and not j.is_relative_to(p),'foreign/shared checkpoint parent')
 lock=j/'job.json';n=r(lock)
 st=p/'private-native-store';r0=st/'snapshots'/f'{SLUG}.json'
 checked=r(r0);files=checked['files']
 need(checked['job_sha256']==h(lock) and checked['verified']==0 and checked['missing']==[[0,148]],'native pre-render recovery is not exact zero-pixel approved source')
 need('Strength_V11_WORKING.blend' in files and 'physical.json' in files and 'owner-palette-proof.json' in files,'missing core exact approved dependencies')
 need(not any(x.startswith('chunks/') or x.endswith('runner-receipt.json') for x in files)
      and not (j/'runner-binding.json').exists() and not list((j/'chunks').glob('*')),'checkpoint already contains unapproved pixels')
 for key,v in files.items():
  digest,size=v['sha256'],v['bytes']
  need(SHA.fullmatch(digest) and size>0,'invalid immutable object entry')
  a=st/'objects'/digest
  need(a.stat().st_size==size and h(a)==digest,'protected native store corrupt')
 cert=p/'checkpoint-recipient.pem'
 need(h(cert)==CERT,'unexpected current root public recovery recipient')
 out=p/'before-render-ciphertext';out.mkdir()
 archive=p/'native-zero.tar'
 subprocess.run(['tar','-C',str(st),'-cf',str(archive),'objects','snapshots'],check=True,timeout=140)
 compressed=p/'native-zero.tar.zst'
 try:
  with compressed.open('xb')as fp:subprocess.run(['zstd','-T2','-1','-c',str(archive)],stdout=fp,check=True,timeout=160)
  final=out/'owner-native-zero.tar.zst.cms'
  subprocess.run(['openssl','cms','-encrypt','-binary','-aes-256-gcm','-in',str(compressed),'-outform','DER','-out',str(final),str(cert)],check=True,timeout=160)
  manifest={'owned_run':int(e['GITHUB_RUN_ID']),'workflow_commit':e['GITHUB_SHA'],'artifact_name':CPP,'ciphertext_sha256':h(final),
     'ciphertext_bytes':final.stat().st_size,'exact_native_job_sha256':h(lock),'snapshot_sha256':h(r0),
     'before_any_pixels':True,'approved_current_ordinal_scope':list(FRAMES),'metadata_does_not_approve_anything':True}
  (out/'owner-native-zero-attestation.json').write_text(json.dumps(manifest,indent=2)+'\n')
 finally:
  for t in (archive,compressed):t.unlink(missing_ok=True)
 print('Exact authorized zero-pixel native locked and owner-only sealed, still requires external readback')
def seal_completed(j,p):
 """Official already-rendered exact four raw checkpoint, protected external before public package."""
 e=environment();need(j.name=='native' and p.name=='ep01-r17-provider-proof' and p.parent==j.parent.parent,'wrong official checkpoint parent')
 lock=j/'job.json';st=p/'private-native-store';manifest=st/'snapshots'/f'{DONE_SLUG}.json'
 s=r(manifest);files=s['files'];expected_missing=[[0,24],[26,62],[64,89],[91,135],[137,148]]
 need(s['job_sha256']==h(lock) and s['verified']==4 and s['missing']==expected_missing,'actual four official completed raw receipt mismatch')
 need('runner-binding.json'in files and 'runner-receipt.json'in files and 'Strength_V11_WORKING.blend'in files,'actual completed renderer receipt or private native missing')
 need({x.rsplit('/',1)[-1]for x in files if x.startswith('chunks/')and x.endswith('.png')}=={f'render_{n:08d}.png'for n in FRAMES},'exact four committed raw PNG files only')
 need(len([x for x in files if x.startswith('chunks/')and x.endswith('/receipt.json')])==4,'exact four separate committed source witness receipts')
 for key,v in files.items():
  name=Path(key);digest,size=v['sha256'],v['bytes']
  need(not name.is_absolute() and '..'not in name.parts and SHA.fullmatch(digest)and size>=0,'unsafe checkpoint file metadata')
  obj=st/'objects'/digest;need(obj.stat().st_size==size and h(obj)==digest,'actual completed protected object mismatch')
 rb=r(j/'runner-binding.json');rr=r(j/'runner-receipt.json')
 need(rb['job_sha256']==h(lock) and rb['fixture_test_only'] is False and rr['binding']==rb and set(rr['frames'])=={str(n)for n in FRAMES},'same complete actual renderer binding required')
 need(rb['run']['run_id']==int(e['GITHUB_RUN_ID']) and rb['run']['workflow_commit']==e['GITHUB_SHA'],'renderer receipt not from this same current actual job')
 for k in FRAMES:
  matches=[n for n in files if n.endswith(f'/render_{k:08d}.png')]
  need(len(matches)==1 and files[matches[0]]['sha256']==rr['frames'][str(k)]['file_sha256'],'actual stock raw receipt and completed archive bytes differ')
 cert=p/'checkpoint-recipient.pem';need(h(cert)==CERT,'wrong current root public recovery certificate')
 out=p/'after-render-ciphertext';out.mkdir()
 arc=p/'native-completed.tar';compressed=p/'native-completed.tar.zst'
 subprocess.run(['tar','-C',str(st),'-cf',str(arc),'objects','snapshots'],check=True,timeout=150)
 try:
  with compressed.open('xb')as f:subprocess.run(['zstd','-T2','-1','-c',str(arc)],stdout=f,check=True,timeout=180)
  cipher=out/'owner-native-completed-four.tar.zst.cms'
  subprocess.run(['openssl','cms','-encrypt','-binary','-aes-256-gcm','-in',str(compressed),'-outform','DER','-out',str(cipher),str(cert)],check=True,timeout=180)
  (out/'owner-native-completed-four-attestation.json').write_text(json.dumps({'owned_run':int(e['GITHUB_RUN_ID']),'workflow_commit':e['GITHUB_SHA'],'artifact_name':COMPLETED,'ciphertext_sha256':h(cipher),'ciphertext_bytes':cipher.stat().st_size,'exact_native_job_sha256':h(lock),'snapshot_sha256':h(manifest),'actual_witness_ordinals':list(FRAMES),'verified_official_count':4,'before_optional_raw_export':True,'no_art_stage_approval':True},indent=2)+'\n')
 finally:
  arc.unlink(missing_ok=True);compressed.unlink(missing_ok=True)
 print('Official completed four-pixel checkpoint owner-only sealed; external readback required BEFORE optional raw exporter')
def archive_proof(p,kind,aid):
 e=environment()
 need(aid>0 and kind in ('initial','completed','raw'),'unexpected proof target')
 path=p/('before-render-ciphertext' if kind=='initial' else 'after-render-ciphertext' if kind=='completed' else 'official-raw-witnesses')
 want=CPP if kind=='initial' else COMPLETED if kind=='completed' else RAW
 local={x.relative_to(path).as_posix():(h(x),x.stat().st_size)for x in path.rglob('*')if x.is_file()}
 names=set(local)
 if kind=='initial':
  need(names=={'owner-native-zero.tar.zst.cms','owner-native-zero-attestation.json'},'unexpected protected export files')
  a=r(path/'owner-native-zero-attestation.json')
  ck=local['owner-native-zero.tar.zst.cms']
  need(a['owned_run']==int(e['GITHUB_RUN_ID']) and a['ciphertext_sha256']==ck[0] and a['ciphertext_bytes']==ck[1] and a['before_any_pixels'] is True and a['artifact_name']==want,'unbound protected recovery file')
 elif kind=='completed':
  need(names=={'owner-native-completed-four.tar.zst.cms','owner-native-completed-four-attestation.json'},'unapproved completed checkpoint output')
  a=r(path/'owner-native-completed-four-attestation.json');ck=local['owner-native-completed-four.tar.zst.cms']
  need(a['owned_run']==int(e['GITHUB_RUN_ID']) and a['workflow_commit']==e['GITHUB_SHA'] and a['artifact_name']==want and a['ciphertext_sha256']==ck[0] and a['ciphertext_bytes']==ck[1] and a['actual_witness_ordinals']==list(FRAMES) and a['verified_official_count']==4 and a['before_optional_raw_export'] is True,'wrong actual completed four checkpoint attestation')
 else:
  png=[v for v in names if v.endswith('.png')]
  need(len(png)==4 and len(names)==16 and all(n.endswith(('.png','.json')) for n in names),'public artifact must contain only the exact four renderer outputs and official receipts')
  for z in FRAMES:need(len([n for n in png if n.endswith(f'/render_{z:08d}.png')])==1,'wrong exact raw witness scope')
 ep=f'repos/{REPO}/actions/artifacts/{aid}';out=p/f'{kind}-independent-artifact-readback';out.mkdir()
 zf=out/'actual-parts.zip'
 for _ in range(12):
  try:
   def gh(*args):return subprocess.check_output(['gh','api',*args],timeout=22)
   m=json.loads(gh(ep))
   need(m['id']==aid and m['name']==want and not m['expired'] and m['workflow_run']['id']==int(e['GITHUB_RUN_ID']) and m['workflow_run']['head_sha']==e['GITHUB_SHA'],'other artifact/scope/revision')
   with zf.open('wb')as outp:subprocess.run(['gh','api',ep+'/zip'],stdout=outp,stderr=subprocess.DEVNULL,check=True,timeout=100)
   oz=h(zf);need(m['digest']=='sha256:'+oz and m['size_in_bytes']==zf.stat().st_size,'external wrapper bytes changed')
   with zipfile.ZipFile(zf)as z:
    need(set(z.namelist())==names and len(z.namelist())==len(names),'unexpected external artifact entries')
    for k,(digest,size) in local.items():
      q=z.getinfo(k); need(q.file_size==size and not q.is_dir(),'actual uploaded member size differs')
      with z.open(k)as s:need(hashlib.file_digest(s,'sha256').hexdigest()==digest,'actual uploaded member body differs')
   (out/'verified-provider-artifact.json').write_text(json.dumps({'artifact_id':aid,'artifact_name':want,'verified_actual_run':int(e['GITHUB_RUN_ID']),
      'exact_wrapper_sha256':oz,'exact_witness_scope':list(FRAMES),'verified_bytes':True,'not_art_or_stage_approval':True},indent=2)+'\n')
   zf.unlink();print(f'Exact independent durable {kind} artifact {aid} verified, no local-copy fallback');return
  except (subprocess.SubprocessError,ValueError,KeyError,OSError,zipfile.BadZipFile):time.sleep(8)
 raise RuntimeError(f'No verified independent live {kind} backup, stop')
if __name__=='__main__':
 command,*a=sys.argv[1:]
 if command=='seal':seal(Path(a[0]).resolve(),Path(a[1]).resolve())
 elif command=='seal-completed':seal_completed(Path(a[0]).resolve(),Path(a[1]).resolve())
 elif command=='readback':archive_proof(Path(a[0]).resolve(),a[1],int(a[2]))
 else:raise SystemExit(2)
