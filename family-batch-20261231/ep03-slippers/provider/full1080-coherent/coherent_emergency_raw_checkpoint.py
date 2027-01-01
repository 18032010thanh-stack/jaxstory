"""One bounded actual current same-job failure fallback. Raw official committed receipts only,
full exact official checkpoint encrypted under owner's existing public cert, external archive readback.
Failure remains failure; no cross-run pixels, no producer/stage approval, no extra render."""
from pathlib import Path
import hashlib,json,os,sys,subprocess,tarfile,time,re,zipfile
from coherent_durable_motion_blocks import env,must,sha,read,write,v1,CERT_SHA,FULL,BOUNDS,SCOPE,START
REPO='18032010thanh-stack/jaxstory'
KEYS={'emergency.tar.zst.cms','emergency-attestation.json'}
def archive_full_store(store,proof,snapshot,out,cert):
 """Same actual official encrypted whole raw fallback archive tested on prior public fixture."""
 must(store.is_dir() and out.is_dir() and not store.is_symlink() and not out.is_symlink(),'missing safe emergency archive source/destination')
 tar=proof/f'{snapshot}.tar';z=proof/f'{snapshot}.tar.zst';cipher=out/'emergency.tar.zst.cms'
 must(not any(p.exists() for p in (tar,z,cipher)),'unexpected emergency raw staging reuse')
 try:
  with tarfile.open(tar,'x')as t:t.add(store,arcname='private-store')
  with z.open('xb')as w:subprocess.run(['zstd','-q','-T2','-1','-c',str(tar)],stdout=w,check=True,timeout=180)
  subprocess.run(['openssl','cms','-encrypt','-binary','-aes-256-gcm','-in',str(z),'-outform','DER','-out',str(cipher),str(cert)],check=True,timeout=180)
  cipher.chmod(0o600)
  return cipher
 finally:
  tar.unlink(missing_ok=True);z.unlink(missing_ok=True)
def prepare(n,job,proof,cert):
 e=env();must(1<=n<=len(BOUNDS) and sha(cert)==CERT_SHA,'wrong exact failure fallback scope/cert')
 j=v1.load_job(job,verify_tools=True);s=j['spec'];must(s.get('production_trial_kind')=='ep03_s01_r29_full1080_coherent_candidate'and s.get('preview_only')is False and s.get('full_candidate_only')is True and s['output_ordinals']==list(FULL),'wrong actual preview job')
 root=proof/'emergency';must(root.is_dir()and not root.is_symlink(),'emergency parent must be preflighted before pixels')
 out=root/f'part-{n:02d}';must(not out.exists()and not out.is_symlink(),'emergency package already present');out.mkdir(mode=0o700)
 raw,miss=v1.scan(job,j,deep=True)
 expected_end=BOUNDS[n-1][1];must(set(raw)<=set(range(START,expected_end+1)),'unexpected future source raw; do not claim fallback')
 store=proof/f'emergency-private-store-{n:02d}';must(not store.exists(),'new private fallback store expected')
 snapshot=f'ep03-r29-full1080-{SCOPE}-emergency-{n:02d}';r=v1.checkpoint(job,store,snapshot)
 must(r['verified']==len(raw),'official emergency receipt mismatch')
 manifest=store/'snapshots'/f'{snapshot}.json';must(sha(manifest)==r['manifest_sha256'],'wrong official emergency checkpoint manifest')
 cipher=archive_full_store(store,proof,snapshot,out,cert)
 write(out/'emergency-attestation.json',{'status':'official current same-job raw failure fallback, no stage or cross-job carry','artifact_name':f'ep03-r29-s01-full1080-{SCOPE}-emergency-block-{n:02d}-ciphertext-only','actual_provider_run':{'run_id':int(e['GITHUB_RUN_ID']),'run_attempt':int(e['GITHUB_RUN_ATTEMPT']),'head':e['GITHUB_SHA'],'runner':e['RUNNER_NAME']},'actual_job_sha256':sha(job/'job.json'),'actual_checkpoint':r,'actual_ciphertext_sha256':sha(cipher),'actual_ciphertext_bytes':cipher.stat().st_size})
 must({p.name for p in out.iterdir()}==KEYS,'emergency package whitelist not exact')
 print('Emergency current raw official checkpoint verified count',r['verified'],'still FAILURE; upload + external readback required.')
def readback(n,proof,aid):
 e=env();must(1<=n<=len(BOUNDS) and aid>0,'wrong actual emergency readback')
 root=proof/'emergency';package=root/f'part-{n:02d}';dest=root/f'readback-{n:02d}';must(not dest.exists()and {p.name for p in package.iterdir()}==KEYS,'wrong emergency local artifact');dest.mkdir(mode=0o700)
 A=read(package/'emergency-attestation.json');endpoint=f'repos/{REPO}/actions/artifacts/{aid}';p=dest/'github.zip.part'
 for attempt in range(8):
  try:
   m=json.loads(subprocess.check_output(['gh','api',endpoint],text=True,timeout=20))
   must(m['id']==aid and not m['expired'] and m['name']==A['artifact_name'] and m['workflow_run']['id']==int(e['GITHUB_RUN_ID']) and m['workflow_run']['head_sha']==e['GITHUB_SHA'],'wrong actual emergency archive identity')
   with p.open('wb')as f:subprocess.run(['gh','api',endpoint+'/zip'],stdout=f,stderr=subprocess.DEVNULL,check=True,timeout=60)
   h=sha(p);must(m['digest']=='sha256:'+h and m['size_in_bytes']==p.stat().st_size,'emergency outer exact live ZIP digest mismatch')
   with zipfile.ZipFile(p)as z:
    must(len(z.namelist())==2 and set(z.namelist())==KEYS,'wrong emergency ZIP members')
    for n in KEYS:
     must(z.getinfo(n).file_size==(package/n).stat().st_size,'emergency actual member size mismatch')
     with z.open(n)as f:must(hashlib.file_digest(f,'sha256').hexdigest()==sha(package/n),'emergency actual member byte mismatch')
   write(dest/'actual-emergency-external-readback.json',{'status':'actual official current failure raw is durable; still no stage approval or carry','id':aid,'archive_sha256':h,'current_run':int(e['GITHUB_RUN_ID']),'head':e['GITHUB_SHA'],'actual_verified_frames':A['actual_checkpoint']['verified']});p.unlink();print('Emergency exact external readback',aid,h,'verified',A['actual_checkpoint']['verified']);return
  except (OSError,ValueError,KeyError,zipfile.BadZipFile,subprocess.SubprocessError):time.sleep(8)
 raise RuntimeError('emergency archive not independently verified; never report durable')
if __name__=='__main__':
 a,*p=sys.argv[1:]
 if a=='prepare':n,j,pr,c=p;prepare(int(n),Path(j).resolve(),Path(pr).resolve(),Path(c).resolve())
 elif a=='readback':n,pr,i=p;readback(int(n),Path(pr).resolve(),int(i))
 else:raise ValueError('unknown emergency stage')
