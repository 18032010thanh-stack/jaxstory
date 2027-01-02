"""Recover this exact authenticated PREP only. Do not claim the rejected old job passed or import its state as an approval. Restore same native, replace only independently verified source-identity metadata. Actual new stock init/capacity/external restore/witness and V1.2 remain separate."""
from pathlib import Path,PurePosixPath
import os,sys,re,json,stat,time,io,zipfile,hashlib,shutil,subprocess,urllib.request,urllib.parse
import public_v11_runner as r, transport_probe as t
REPO='18032010thanh-stack/jaxstory';BR='jax-family-four-sick-20261231';LIMIT=101*1024**2
def need(x,m):
 if not x:raise ValueError(m)
class HttpsRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,req,fp,code,msg,hdrs,url):
  need(urllib.parse.urlparse(url).scheme=='https','https only');n=super().redirect_request(req,fp,code,msg,hdrs,url)
  if n is not None and urllib.parse.urlparse(n.full_url).hostname!=urllib.parse.urlparse(req.full_url).hostname:n.remove_header('Authorization')
  return n
op=urllib.request.build_opener(HttpsRedirect())
def api(x):
 u='https://api.github.com/repos/'+REPO+'/actions/'+x;return op.open(urllib.request.Request(u,headers={'Authorization':'Bearer '+os.environ['GITHUB_TOKEN'],'User-Agent':'jax-production-native-resume','Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28'}),timeout=120)
def gh(x):
 with api(x) as f:return json.load(f)
def provider(g):
 old=g['source_context'];j=gh('jobs/'+str(g['source_job_id']));run=gh('runs/'+old['run_id']);a=gh('artifacts/'+str(g['source_scope']['artifact_id']))
 need(j['id']==g['source_job_id'] and j['run_id']==run['id']==int(old['run_id']) and j['run_attempt']==run['run_attempt']==1 and j['head_sha']==run['head_sha']==old['workflow_commit']and run['head_branch']==BR and j['runner_name']==old['runner_name'] and j['name']==old['job']and j['labels']==['ubuntu-24.04'] and j['status']==run['status']=='completed'and j['conclusion']==run['conclusion']=='failure','old rejected production scope mismatch')
 # The old production was explicitly rejected for a missing metadata field. Its actual PREP and artifact steps nevertheless succeeded; there was NO render.
 need(any(x['name']=='Restricted native and complete global contract for actual reviews'and x['conclusion']=='success'for x in j['steps']) and any(x['name']=='Render only the two required source pairs within V1.1 production'and x['conclusion']=='skipped'for x in j['steps']),'prior successful PREP or no-render proof missing')
 need(a['id']==g['source_scope']['artifact_id']and a['name']==g['source_artifact_name']and not a['expired']and a['digest']=='sha256:'+g['source_scope']['archive_sha256'] and a['workflow_run']['id']==j['run_id']and a['workflow_run']['head_sha']==j['head_sha']and 0<a['size_in_bytes']<LIMIT,'prior PREP artifact disagrees')
def access(w,g,pub):
 need(r.digest(w/'prior.zip')==g['source_scope']['archive_sha256'],'prior ZIP digest mismatch')
 with zipfile.ZipFile(w/'prior.zip')as z:
  a=z.infolist();need(len(a)==1 and a[0].filename=='preflight-private.enc'and a[0].file_size<LIMIT and stat.S_IFMT(a[0].external_attr>>16)in(0,stat.S_IFREG),'one strictly limited sealed preparation object required');raw=z.read(a[0])
 ob=json.loads(raw);need(set(ob)=={'header','nonce','wrapped','ciphertext'},'invalid envelope');head={'schema':1,'suite':'RSA-OAEP-SHA256/AES-256-GCM','context':{**g['source_context'],'direction':'prep-private'},'recipient':t.fingerprint(t.serialization.load_pem_public_key(pub.read_bytes()))};scope={**g['source_scope'],'envelope_sha256':t.digest(raw),'header_sha256':t.digest(t.canonical(ob['header'])),'wrapped_sha256':t.digest(t.dec64(ob['wrapped']))};need(ob['header']==head and scope==g['source_scope'],'original header, wrap or bytes differ');return ob,scope
def start(w,g,ad,pub):
 provider(g);w.mkdir(mode=0o700);(w/'public').mkdir(mode=0o700)
 with api('artifacts/'+str(g['source_scope']['artifact_id'])+'/zip')as f,(w/'prior.zip').open('xb')as out:
  n=0
  while blk:=f.read(2**20):
   n+=len(blk);need(n<=LIMIT,'provider size cap');out.write(blk)
 old,scope=access(w,g,pub);f=t.keygen(w/'runner-private.pem',w/'public/runner-public.pem');ctx={**r.ctx(),'challenge':os.urandom(32).hex(),'admission_sha256':r.digest(ad),'source_artifacts':{'prep':scope}};r.record(w/'public/context.json',{'context':ctx,'fingerprint':f,'requests':{'prep':{'scope':scope,'header':old['header'],'wrapped':old['wrapped']}}})
def receive(w,g,ctx):
 u='https://raw.githubusercontent.com/'+REPO+'/'+BR+'/family-production/control/'+r.ctx()['run_id']+'/sick-prep-data-grant.enc';deadline=time.monotonic()+2400
 while time.monotonic()<deadline:
  try:
   with urllib.request.urlopen(urllib.request.Request(u+'?n='+str(time.time_ns()),headers={'Cache-Control':'no-cache'}),timeout=10) as f:blob=f.read(131073)
  except OSError:time.sleep(4);continue
  need(len(blob)<=131072,'grant too large');raw=t.decrypt(w/'runner-private.pem',blob,{**ctx,'direction':'sick-prep-data-grant'});gr=json.loads(raw);need(set(gr)=={'schema','context','grants'}and gr['schema']==1 and gr['context']==ctx and set(gr['grants'])=={'prep'},'unexpected grant');return gr['grants']['prep']
 raise TimeoutError('awaiting exact scoped input')
def restore(w,g,ad,pub,src):
 provider(g);old,scope=access(w,g,pub);ctx=r.read(w/'public/context.json')['context'];need(all(ctx[k]==v for k,v in r.ctx().items())and ctx['source_artifacts']=={'prep':scope}and ctx['admission_sha256']==r.digest(ad),'current challenge basis differs');entry=receive(w,g,ctx);need(set(entry)=={'scope','data_key'}and entry['scope']==scope,'wrong one-file scope');key=t.dec64(entry['data_key']);need(len(key)==32,'bad scoped data key');(w/'runner-private.pem').unlink();raw=t.AESGCM(key).decrypt(t.dec64(old['nonce']),t.dec64(old['ciphertext']),t.canonical(old['header']));del key,entry,old
 stage=w.parent/'current-scene';got={};stage.mkdir(mode=0o700)
 with zipfile.ZipFile(io.BytesIO(raw))as z:
  lis=z.infolist();need(len(lis)<=200 and len({j.filename for j in lis})==len(lis)and sum(j.file_size for j in lis)<170*1024**2,'bounded exact inputs')
  for i in lis:
   nm=i.filename;p=PurePosixPath(nm);need(p.as_posix()==nm and not p.is_absolute()and '..'not in p.parts and '\\' not in nm and stat.S_IFMT(i.external_attr>>16)in (0,stat.S_IFREG)and not i.is_dir(),'unsafe archive member')
   if nm=='prepare.log':continue
   need(p.parts[0]in {'scene','episode-global-lock'}and len(p.parts)>=2,'unexpected archive content');dst=stage/nm;need(dst.resolve().is_relative_to(stage),'unsafe destination');dst.parent.mkdir(parents=True,mode=0o700,exist_ok=True)
   with z.open(i)as ix,dst.open('xb')as ox:shutil.copyfileobj(ix,ox,2**20)
   got[nm]=r.digest(dst)
 need(len(got)==g['input_count']and t.digest(t.canonical(got))==g['aggregate_manifest_sha256'],'full original native input manifest differs');j=stage/'scene';cf=j/'cinematic.json';prior=r.read(cf);need(r.digest(cf)==g['old_cinematic_sha256']and 'source_sha256' not in prior,'old candidate no longer matches');required={'native.blend':'native_sha256','native.json':'snapshot_sha256','contract.json':'contract_sha256','spec.json':'spec_sha256','source-clock.json':'source_clock_sha256'}
 need(all(r.digest(j/a)==g[b]for a,b in required.items()),'incorrect native/contract evidence')
 # Never execute files inside the recovered prep. Generate in fresh scratch using reviewed checkout, prove both companion outputs unchanged before replacing single plan.
 policy=src/'s06/evidence_policy.py';need(r.digest(policy)==g['generator_sha256'],'corrected exact source generator changed');scratch=w/'corrected';scratch.mkdir();shutil.copyfile(j/'contract.json',scratch/'contract.json');subprocess.run([sys.executable,str(policy),str(scratch)],check=True)
 need(all(r.digest(scratch/n)==r.digest(j/n)for n in ('source-camera-evidence.json','assets.json')),'producer source regeneration changed unrelated inputs');fc=scratch/'cinematic.json';v=r.read(fc);need(v.pop('source_sha256')==r.read(j/'source-clock.json')['source_sha256']and v==prior and r.digest(fc)==g['corrected_cinematic_sha256'],'nonmetadata change to original acting plan');shutil.copyfile(fc,cf);out=w.parent/'jax-output';out.mkdir(mode=0o700)
 import sick_s06_production as prod
 prod.seal(stage,out,pub,'preflight',False);r.record(out/'prior-prep-restore-public.json',{'context':r.ctx(),'prior':g['source_context'],'prior_archive_sha256':scope['archive_sha256'],'prior_job_id':g['source_job_id'],'prior_artifact_id':scope['artifact_id'],'source_input_count':len(got),'prior_manifest_sha256':g['aggregate_manifest_sha256'],'native_sha256':g['native_sha256'],'snapshot_sha256':g['snapshot_sha256'],'updated_only':'cinematic.json/source_sha256','cinematic_sha256':r.digest(cf),'status':'same authenticated actual native prepared; fresh three-role stock controls and provider restore still mandatory'})
if __name__=='__main__':
 os.umask(0o077);mode=sys.argv[1];ad,pub,src=map(lambda x:Path(x).resolve(),sys.argv[2:5]);g=r.read(ad);c=r.ctx();need(os.environ['GITHUB_ACTIONS']=='true'and os.environ['GITHUB_REF']=='refs/heads/'+BR and c['repository']==g['repository']==REPO and g['branch']==BR and c['job']=='complete-source-scene-v11'and c['run_attempt']=='1'and c['run_id']!=g['source_context']['run_id'] and g['source_context']['run_id']=='53227743124'and g['source_job_id']==164833285795,'runner scope');w=Path(os.environ['RUNNER_TEMP']).resolve()/'sick-prep-resume'
 if mode=='challenge':start(w,g,ad,pub)
 elif mode=='restore':restore(w,g,ad,pub,src)
 else:raise ValueError('invalid phase')
