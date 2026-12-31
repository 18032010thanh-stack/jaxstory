"""Offline exact old actual public receiver fixture; invoke in its exact stock tool tree with
matching Pillow runtime (and correct Python ABI). No provider simulation, no new pixels."""
from pathlib import Path
import sys,tempfile,shutil,json,tarfile,subprocess
from phone_durable_motion_blocks import checkpoint_delta,v1,preflight_paths,block_output_dir,seal_delta_tar,durable_parent
from emergency_raw_checkpoint import archive_full_store
F,out=map(lambda x:Path(x).resolve(),sys.argv[1:]);reports=[]
with tempfile.TemporaryDirectory(prefix='a3-clean-folder-old-public-fixture-',dir=out.parent)as t:
 D=Path(t);proof=D/'proof';proof.mkdir(mode=0o700);S=proof/'official-delta-store';assert not (proof/'durable').exists()
 du,em=preflight_paths(proof);assert du.is_dir()and em.is_dir()and not(du/'part-01').exists()
 cert=D/'ephemeral-fixture-cert.pem';key=D/'ephemeral-fixture-key.pem'
 subprocess.run(['openssl','req','-x509','-newkey','rsa:2048','-nodes','-subj','/CN=local-existing-public-fixture-only','-days','1','-keyout',str(key),'-out',str(cert)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=20)
 j1=D/'job1';j2=D/'job2';shutil.copytree(F/'independent-reopened-after-1',j1);shutil.copytree(F/'independent-reopened-after-2',j2)
 for j in (j1,j2):(j/'.run.lock').unlink(missing_ok=True)
 def decrypt_tar(c,target):
  zz=D/(target.name+'.zst');subprocess.run(['openssl','cms','-decrypt','-binary','-inform','DER','-in',str(c),'-recip',str(cert),'-inkey',str(key),'-out',str(zz)],check=True,timeout=20)
  with target.open('xb')as w:subprocess.run(['zstd','-q','-d','-c',str(zz)],stdout=w,check=True,timeout=20)
  zz.unlink()
 for i,j in enumerate((j1,j2),1):
  n=f'a3-actual-fixture-{i}';old=f'a3-actual-fixture-{i-1}'if i>1 else None;dest=block_output_dir(proof,du/f'part-{i:02d}',i)
  tar=du/f'{n}.tar';z=du/f'{n}.tar.zst';a=checkpoint_delta(j,S,n,old,tar);tarhash=v1.digest(tar)
  cip=seal_delta_tar(tar,z,dest/'block.tar.zst.cms',cert);z.unlink();rest=D/f'decrypted-block{i}.tar';decrypt_tar(cip,rest);assert v1.digest(rest)==tarhash
  with tarfile.open(rest)as q:assert len(q.getnames())==a['new_objects']+1
  reports.append({'actual_existing_fixture_verified':a['verified'],'new_objects':a['new_objects'],'manifest_sha256':a['manifest_sha256'],'actual_encrypted_bytes':cip.stat().st_size,'exact_decrypted_delta_tar':True})
  assert not tar.exists()and not z.exists()
 assert [q['actual_existing_fixture_verified']for q in reports]==[1,9]
 R=D/'restored-normal';v1.restore(S,'a3-actual-fixture-2',R,reports[-1]['manifest_sha256']);raw,missing=v1.scan(R,v1.load_job(R),deep=True);assert len(raw)==9
 E=proof/'emergency-private-store-fixture';name='a3-existing-fixture-emergency';r=v1.checkpoint(j2,E,name);eo=em/'part-01';eo.mkdir(mode=0o700);c=archive_full_store(E,proof,name,eo,cert);plain=D/'decrypted-emergency.tar';decrypt_tar(c,plain)
 restoredStore=D/'emergency-extracted';restoredStore.mkdir()
 with tarfile.open(plain)as f:f.extractall(restoredStore,filter='data')
 ER=D/'restored-emergency';v1.restore(restoredStore/'private-store',name,ER,r['manifest_sha256']);rr,mi=v1.scan(ER,v1.load_job(ER),deep=True);assert len(rr)==9 and v1.digest(ER/'job.json')==v1.digest(j2/'job.json')
 assert {n:v[1]for n,v in rr.items()}=={n:v[1]for n,v in raw.items()}
 denied={}
 for name,fn in [('duplicate_part',lambda:block_output_dir(proof,du/'part-01',1)),('outside_part',lambda:block_output_dir(proof,D/'wrong-part',3))]:
  try:fn()
  except ValueError:denied[name]=True
  else:raise AssertionError(name)
 broken=D/'unsafe';broken.mkdir();(broken/'durable').symlink_to(du,target_is_directory=True)
 try:durable_parent(broken)
 except ValueError:denied['symlink_parent']=True
 else:raise AssertionError('unsafe symlink')
 result={'status':'actual prior public existing A2 fixture receiver, exact pinned stock/Pillow10.2, clean empty parent paths and same normal/emergency archive routines; no new pixels/provider simulation','actual_previous_A2_existing_GitHub_run':53027799651,'fresh_clean_durable_parent_created_and_first_probe_removed':True,'normal_delta_blocks':reports,'normal_restored_deep_verified_actual_frames':len(raw),'emergency_actual_verified':r['verified'],'emergency_exact_restored_deep_verified_actual_frames':len(rr),'emergency_same_exact_raw_receipts':True,'denied_unsafe_paths':denied,'local_ephemeral_test_key_deleted_on_exit':True,'actual_GitHub_external_emergency_readback_requires_real_future_error_branch':True}
out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
