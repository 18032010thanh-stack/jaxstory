"""Scoped restore transport for one already-authorized production checkpoint. No private key/data is present in code."""
import argparse,base64,hashlib,io,json,os,re,stat,subprocess,sys,time,urllib.error,urllib.request,zipfile
from pathlib import Path
import resume_k95 as const
OLD={'repository':const.REPO,'run_id':'53068654364','run_attempt':'1','job':'scene-witness','runner_name':'GitHub Actions 1000013157','workflow_commit':'91467037b93c37fe832b022034abf5e2a4d130df','direction':'input-lock-private'}
OLD_ID=18373950424
OLD_ZIP='6d50a6f520299538a86e569f7ff181a07c9cf495eee129c42accfce1dd604ee0'
OLD_ENC='71cdf12463cb12b0a20d56eeb30e254e422592df977aaacea7c6d6b563fcfcfe'
OLD_HEADER='4e56f3921f27f32f16870d9443d03b2fd058021c8150c2443c0f30cf9dbca02a'
OLD_RECIP='39054b12223ba1aec1de88bb2c733ba1f48e2ff528f89336e99542a28002eef4'
OLD_NAME='jax-dibs-input-lock-private-53068654364'
MOD='3e33033e6bfc8301f15f39b1d90e9b58cc8c8a8ff752d2ef870aa977ba9d166a'
def need(c,m):
 if not c:raise ValueError(m)
def dig(b):return hashlib.sha256(b).hexdigest()
def sha(p):return hashlib.file_digest(Path(p).open('rb'),'sha256').hexdigest()
def j(p):return json.loads(Path(p).read_bytes())
def old(z,crypt):
 need(z.is_file()and not z.is_symlink()and z.stat().st_size==16870717 and sha(z)==OLD_ZIP,'old transport ZIP not exact')
 with zipfile.ZipFile(z)as f:
  need(f.namelist()==['input-lock-private.enc']and f.infolist()[0].file_size==16870559,'wrong old envelope member')
  e=f.read('input-lock-private.enc')
 need(dig(e)==OLD_ENC,'old inner transport changed');o=json.loads(e);h=o['header']
 need(set(o)=={'header','wrapped','nonce','ciphertext'}and h['schema']==1 and h['suite']=='RSA-OAEP-SHA256/AES-256-GCM' and h['context']==OLD and h['recipient']==OLD_RECIP and dig(crypt.canonical(h))==OLD_HEADER,'wrong old sealed header')
 return o
def bctx(c,fp):return {**c,'suite_purpose':'authorized-single-checkpoint-restore','fresh_recipient_sha256':fp,'prior_artifact_id':OLD_ID,'prior_zip_sha256':OLD_ZIP,'prior_envelope_sha256':OLD_ENC,'prior_authenticated_header_sha256':OLD_HEADER,'input_lock_sha256':const.HMAN,'production_job_sha256':const.HJOB,'ordinal':95}
def prov(c,info):
 need(c['repository']==const.REPO and c['run_attempt']=='1'and c['run_id']!=OLD['run_id']and re.fullmatch(r'[0-9a-f]{40}',c['workflow_commit']) and re.fullmatch(r'[0-9a-f]{64}',c['challenge']),'wrong new context')
 need(c['job']=='scene-resume-k95'and info['id']==c['job_id']and int(info['id'])>0 and info['run_id']==int(c['run_id'])and int(info['run_attempt'])==1 and info['head_sha']==c['workflow_commit']and info['name']==c['job']and info['runner_name']==c['runner_name']and info['status']=='in_progress'and info['runner_group_name']=='GitHub Actions'and info['labels']==['ubuntu-24.04'],'wrong live public standard job')
def provider_artifact(q,aid,sha256,run,commit,name):
 need(q['id']==aid and q['name']==name and q['expired']is False and q['digest']=='sha256:'+sha256 and q['workflow_run']['id']==int(run) and q['workflow_run']['head_sha']==commit and q['workflow_run']['head_repository_id']==q['workflow_run']['repository_id']==1505824464 and q['workflow_run']['head_branch']=='jax-family-four-dibs-20261231','wrong provider artifact identity or checksum')
def getkey(q,ct):
 need(os.environ.get('GITHUB_ACTIONS')!='true','root-only private operation')
 ar=j(q.artifact_readback);js=j(q.job_readback)
 # Downloaded challenge zip and root-side provider readbacks are independent; bind every step to the actual live job.
 need(sha(q.challenge_zip)==ar['digest'].removeprefix('sha256:') and q.challenge_zip.stat().st_size==ar['size_in_bytes']<16384,'challenge provider ZIP digest')
 with zipfile.ZipFile(q.challenge_zip)as f:
  need(sorted(f.namelist())==['context.json','runner-public.pem'] and all(i.file_size<4096 for i in f.infolist()),'unexpected challenge archive')
  ticket=json.loads(f.read('context.json'));pemb=f.read('runner-public.pem')
 c=ticket['context'];fp=ticket['fingerprint'];prov(c,js)
 provider_artifact(ar,ar['id'],sha(q.challenge_zip),c['run_id'],c['workflow_commit'],'jax-dibs-k95-key-'+c['run_id'])
 pub=ct.serialization.load_pem_public_key(pemb);need(ct.fingerprint(pub)==fp,'challenge public key changed')
 # Legitimate recipient rewraps ONLY the single authorized artifact payload key. Original recipient private key never leaves root.
 o=old(q.original_zip,ct);pkey=ct.serialization.load_pem_private_key(q.root_private.read_bytes(),password=None);need(ct.fingerprint(pkey.public_key())==OLD_RECIP,'wrong original recipient')
 cek=pkey.decrypt(ct.dec64(o['wrapped']),ct.oaep());need(len(cek)==32,'invalid original archive key')
 with __import__('tempfile').TemporaryDirectory()as tmp:
  pp=Path(tmp)/'authorized-recipient.pem';pp.write_bytes(pemb)
  b=ct.encrypt(pp,ct.canonical({'kind':'one-archive-content-key','artifact':OLD_ID,'key':ct.enc64(cek)}),bctx(c,fp))
 with q.out.open('xb')as f:f.write(b)
def unpack(raw,dest):
 need(len(raw)<24_000_000 and not dest.exists(),'restore storage must be fresh and bounded')
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  names=z.namelist();need(len(names)==len(set(names))and len(names)<=85,'duplicate/excess archive members');mp='store/snapshots/input-lock.json'
  need(mp in names and z.getinfo(mp).file_size<30000,'missing manifest');mb=z.read(mp);need(dig(mb)==const.HMAN,'manifest mismatch');m=json.loads(mb)
  need(m['job_sha256']==const.HJOB and m['verified']==0 and m['missing']==[[0,113]]and len(m['files'])==66,'wrong immutable manifest scope');allowed={mp:(len(mb),const.HMAN)}
  for x in m['files'].values():
   hh=x['sha256'];need(re.fullmatch(r'[0-9a-f]{64}',hh)and type(x['bytes'])is int and 0<x['bytes']<5_000_000,'bad store object');allowed['store/objects/'+hh]=(x['bytes'],hh)
  need(len(allowed)==67 and sum(v[0]for v in allowed.values())<47_000_000,'store overflow');need(set(n for n in names if n.startswith('store/')and n!='store/.run.lock')==set(allowed),'wrong store members')
  if 'store/.run.lock' in names:
   marker=z.getinfo('store/.run.lock');need(marker.file_size==0 and stat.S_IFMT(marker.external_attr>>16) in (0,stat.S_IFREG),'unsafe old lock marker')
  need(set(names)-set(allowed)-{'store/.run.lock'}=={'controller/'+k for k in ['authorization-evidence.json','capacity-readback.json','capacity.json','job-provider-readback.json','private-stage.log']},'unexpected historical controller members')
  dest.mkdir(mode=0o700,parents=True,exist_ok=False)
  # Only exact content-addressed regular objects from the authenticated store, never old controller/approvals, no extractall.
  for n,(size,hh) in allowed.items():
   it=z.getinfo(n);kind=stat.S_IFMT(it.external_attr>>16);need(not it.is_dir()and kind in (0,stat.S_IFREG)and it.file_size==size,'unsafe archive member')
   data=z.read(it);need(dig(data)==hh,'store object mismatch');p=dest/n;p.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
   with p.open('xb')as fw:fw.write(data)
def runner(q,ct):
 env=ct.envctx();need(os.getenv('GITHUB_ACTIONS')=='true'and env['repository']==const.REPO and env['job']=='scene-resume-k95'and env['run_attempt']=='1','actual new runner expected')
 temp=Path(os.environ['RUNNER_TEMP']).resolve(strict=True);w=q.work.resolve();need(w.is_relative_to(temp)and w!=temp,'ephemeral workspace only')
 if q.mode=='key':
  w.mkdir(mode=0o700,parents=True,exist_ok=False);out=w/'public';out.mkdir(mode=0o700);fp=ct.keygen(w/'private.pem',out/'runner-public.pem')
  def api(path):return json.loads(subprocess.check_output(['gh','api','repos/'+const.REPO+'/'+path],timeout=35))
  live=api('actions/runs/'+env['run_id']+'/jobs?per_page=100');select=[row for row in live['jobs']if row.get('name')==env['job']and row.get('runner_name')==os.environ['RUNNER_NAME']and row.get('status')=='in_progress'];need(len(select)==1,'cannot authenticate single live runner')
  c={**env,'runner_name':os.environ['RUNNER_NAME'],'job_id':select[0]['id'],'challenge':os.urandom(32).hex()};prov(c,select[0]);(out/'context.json').write_bytes(ct.canonical({'context':c,'fingerprint':fp}))
  meta=api('actions/artifacts/'+str(OLD_ID));provider_artifact(meta,OLD_ID,OLD_ZIP,OLD['run_id'],OLD['workflow_commit'],OLD_NAME)
  with (w/'prior.zip').open('xb')as f:subprocess.run(['gh','api','repos/'+const.REPO+'/actions/artifacts/'+str(OLD_ID)+'/zip'],stdout=f,check=True,timeout=120)
  old(w/'prior.zip',ct);return
 t=j(w/'public/context.json');c=t['context'];fp=t['fingerprint'];need(all(c.get(k)==v for k,v in env.items())and c['runner_name']==os.environ['RUNNER_NAME'],'runtime context drift')
 url='https://raw.githubusercontent.com/'+const.REPO+'/jax-family-four-dibs-20261231/family-production/control/'+env['run_id']+'/rekey.json';end=time.monotonic()+900;blob=None
 while time.monotonic()<end:
  try:
   req=urllib.request.Request(url+'?v='+str(time.time_ns()),headers={'Cache-Control':'no-cache','User-Agent':'jax-single-input-restore'});res=urllib.request.urlopen(req,timeout=12)
   with res:blob=res.read(12001)
   need(0<len(blob)<=12000,'invalid grant length');break
  except urllib.error.HTTPError as ex:
   if ex.code!=404:raise
  except (TimeoutError,urllib.error.URLError):pass
  time.sleep(5)
 need(blob is not None,'restore grant absent');kjson=json.loads(ct.decrypt(w/'private.pem',blob,bctx(c,fp)));need(set(kjson)=={'kind','artifact','key'}and kjson['kind']=='one-archive-content-key'and kjson['artifact']==OLD_ID,'wrong grant scope')
 cek=ct.dec64(kjson['key']);need(len(cek)==32,'wrong archive key size')
 o=old(w/'prior.zip',ct);raw=ct.AESGCM(cek).decrypt(ct.dec64(o['nonce']),ct.dec64(o['ciphertext']),ct.canonical(o['header']));unpack(raw,w/'received');(w/'private.pem').unlink()
def main():
 os.umask(0o077);ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['key','receive','root-grant']);ap.add_argument('--runner-modules',required=True,type=Path);ap.add_argument('--work',type=Path);ap.add_argument('--challenge-zip',type=Path);ap.add_argument('--artifact-readback',type=Path);ap.add_argument('--job-readback',type=Path);ap.add_argument('--root-private',type=Path);ap.add_argument('--original-zip',type=Path);ap.add_argument('--out',type=Path);q=ap.parse_args();m=q.runner_modules.resolve(strict=True);need(sha(m/'transport_probe.py')==MOD,'upstream transport library changed');sys.path.insert(0,str(m));import transport_probe as ct
 if q.mode=='root-grant':getkey(q,ct)
 else:runner(q,ct)
if __name__=='__main__':main()
