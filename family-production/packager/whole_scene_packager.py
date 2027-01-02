"""Package a completed GitHub-origin WHOLE V1.2 scene, not a renderer. Only stock aggregate + picture; exact current runner key grant, actual old provider+artifact checks, no raw upload. The prior controller is never executed or treated as authority."""
from pathlib import Path,PurePosixPath
import os,sys,stat,re,json,io,zipfile,urllib.request,urllib.parse,time,shutil,hashlib
import public_v11_runner as r, transport_probe as t
REPO='18032010thanh-stack/jaxstory';MAX_CIPHER=1900*1024**2;MAX_MEMBER=1700*1024**2
reg=lambda pattern,x:bool(isinstance(x,str)and re.fullmatch(pattern,x))
hpat='[a-f0-9]{64}';hs=lambda x:reg(hpat,x)
def need(x,m):
 if not x:raise ValueError(m)
def pin(ad):
 g=r.read(ad);c=r.ctx();br=g['branch'];need(os.environ.get('GITHUB_ACTIONS')=='true'and c['repository']==g['repository']==REPO and c['job']=='whole-scene-packager'and c['run_attempt']=='1'and reg('jax-family-four-(dibs|sick|spelling|hate)-20261231',br)and os.environ['GITHUB_REF']=='refs/heads/'+br,'wrong production packaging context')
 old=g['source_context'];need(set(old)=={'repository','run_id','run_attempt','job','workflow_commit','runner_name'}and old['repository']==REPO and reg('[A-Za-z0-9_-]{1,70}',old['job'])and old['run_attempt']=='1' and old['run_id'].isdigit()and int(old['run_id'])>0 and old['run_id']!=c['run_id'] and reg('[0-9a-f]{40}',old['workflow_commit'])and old['runner_name'].startswith('GitHub Actions ')and int(g['source_job_id'])>0,'invalid old renderer identity');need(g['schema']==1 and set(g['artifacts'])=={'lock','raw'}and g['episode']in{'family-four-dibs','family-four-hate','family-four-sick','family-four-spelling'}and reg('[a-zA-Z0-9_.-]{1,100}',g['scene']),'bad admission')
 need(all(hs(g[n])for n in ('source_v12_job_sha256','source_v12_manifest_sha256','stock_v11_lock_sha256','contract_sha256','source_runner_receipt_sha256')),'missing immutable source hashes');lo,hi=g['output_ordinals'];need(type(lo)is int and type(hi)is int and 0<=lo<=hi<10000 and hi-lo<1600,'invalid complete range')
 for lab,f in g['artifacts'].items():
  suffix=('-lock-private-'if lab=='lock'else'-complete-private-')+old['run_id'];need(reg('[a-z0-9-]{5,120}',f['name'])and f['name'].endswith(suffix)and type(f['id'])is int and f['id']>0 and hs(f['sha256']),'invalid old artifact')
 return g,c
class Redirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,req,fp,code,msg,hdrs,url):
  need(urllib.parse.urlparse(url).scheme=='https','HTTPS only');q=super().redirect_request(req,fp,code,msg,hdrs,url)
  if q is not None and urllib.parse.urlparse(q.full_url).hostname!=urllib.parse.urlparse(req.full_url).hostname:q.remove_header('Authorization')
  return q
OP=urllib.request.build_opener(Redirect())
def api(s):
 u='https://api.github.com/repos/'+REPO+'/actions/'+s;return OP.open(urllib.request.Request(u,headers={'Authorization':'Bearer '+os.environ['GITHUB_TOKEN'],'Accept':'application/vnd.github+json','User-Agent':'jax-scene-official-packager','X-GitHub-Api-Version':'2022-11-28'}),timeout=120)
def gh(s):
 with api(s)as f:return json.load(f)
def update(g,w):
 old=g['source_context'];rid=old['run_id'];j=gh('jobs/'+str(g['source_job_id']));run=gh('runs/'+rid)
 need(str(run['id'])==rid and run['head_sha']==old['workflow_commit']and run['head_branch']==g['branch']and str(run['run_attempt'])=='1'and run['status']=='completed'and run['conclusion']=='success','source run did not finish successfully')
 need(str(j['run_id'])==rid and j['id']==g['source_job_id']and j['head_sha']==old['workflow_commit']and j['status']=='completed'and j['conclusion']=='success'and j['name']==g.get('source_job_name',old['job'])and j['runner_name']==old['runner_name']and j['labels']==['ubuntu-24.04'],'source job not verified')
 for lab,f in g['artifacts'].items():
  a=gh('artifacts/'+str(f['id']));need(a['id']==f['id'] and a['name']==f['name']and not a['expired']and a['digest']=='sha256:'+f['sha256']and str(a['workflow_run']['id'])==rid and a['workflow_run']['head_sha']==old['workflow_commit']and 0<a['size_in_bytes']<=MAX_CIPHER,'provider artifact readback differs')
  # Keep only provider factual fields for evidence; signed download URLs not recorded.
  r.record(w/(lab+'-api.json'),{k:a[k]for k in ('id','name','size_in_bytes','expired','digest','workflow_run','created_at')})
 r.record(w/'job-api.json',{k:j[k]for k in ('id','run_id','run_attempt','name','head_sha','status','conclusion','runner_name','labels','started_at','completed_at')});r.record(w/'run-api.json',{k:run[k]for k in ('id','run_attempt','head_sha','head_branch','status','conclusion','created_at','updated_at')})
def phase_for(lab):return ('v12-input-private'if lab=='lock'else 'full-scene-private')
def archive(w,lab):return w/(lab+'.zip')
def download(f,dst):
 done=0;h=hashlib.sha256()
 with api('artifacts/'+str(f['id'])+'/zip')as resp,dst.open('xb')as o:
  while blk:=resp.read(2**20):
   done+=len(blk);need(done<=MAX_CIPHER,'artifact size cap');h.update(blk);o.write(blk)
 need(h.hexdigest()==f['sha256'],'old provider archive bytes disagree')
def access(w,g,lab,rootpub,headeronly=False):
 a=archive(w,lab);f=g['artifacts'][lab];need(r.digest(a)==f['sha256'],'cached archive changed')
 with zipfile.ZipFile(a)as z:
  li=z.infolist();need(len(li)==1 and li[0].filename==phase_for(lab)+'.enc' and li[0].file_size<MAX_CIPHER and stat.S_IFMT(li[0].external_attr>>16) in (0,stat.S_IFREG),'bad ciphertext archive');buf=z.read(li[0])
 obj=json.loads(buf);need(set(obj)=={'header','wrapped','nonce','ciphertext'},'invalid original envelope');pub=t.serialization.load_pem_public_key(rootpub.read_bytes());need(obj['header']=={'schema':1,'suite':'RSA-OAEP-SHA256/AES-256-GCM','context':{**g['source_context'],'direction':phase_for(lab)},'recipient':t.fingerprint(pub)},'old authenticated context not render job');scope={'artifact_id':f['id'],'archive_sha256':f['sha256'],'envelope_sha256':t.digest(buf),'header_sha256':t.digest(t.canonical(obj['header'])),'wrapped_sha256':t.digest(t.dec64(obj['wrapped']))}
 if headeronly:return {'scope':scope,'header':obj['header'],'wrapped':obj['wrapped']}
 return scope,obj
def key(ad,w,pub):
 g,c=pin(ad);w.mkdir(mode=0o700,parents=True,exist_ok=False);(w/'public').mkdir(mode=0o700);update(g,w);requests={}
 for lab,f in g['artifacts'].items():
  download(f,archive(w,lab));requests[lab]=access(w,g,lab,pub,True)
 fp=t.keygen(w/'runner-private.pem',w/'public/runner-public.pem');ctx={**c,'challenge':os.urandom(32).hex(),'admission_sha256':r.digest(ad),'source_artifacts':{k:v['scope']for k,v in requests.items()}};r.record(w/'public/context.json',{'context':ctx,'fingerprint':fp,'requests':requests})
def waitg(g,w):
 old=g['source_context'];ctx=r.read(w/'public/context.json')['context'];c=r.ctx();need(all(ctx[n]==v for n,v in c.items()),'packager key/context changed')
 u='https://raw.githubusercontent.com/'+REPO+'/'+g['branch']+'/family-production/control/'+c['run_id']+'/picture-data-grant.enc';deadline=time.monotonic()+1800
 while time.monotonic()<deadline:
  try:
   resp=urllib.request.urlopen(urllib.request.Request(u+'?nonce='+str(time.time_ns()),headers={'Cache-Control':'no-cache'}),timeout=10);blob=resp.read(128*1024+1);resp.close()
  except OSError:time.sleep(4);continue
  need(len(blob)<=128*1024,'grant size');gr=json.loads(t.decrypt(w/'runner-private.pem',blob,{**ctx,'direction':'whole-scene-data-grant'}));need(gr['schema']==1 and gr['context']==ctx and set(gr['grants'])=={'raw','lock'},'wrong root grant');(w/'runner-private.pem').unlink();return gr
 raise TimeoutError('no authenticated root grant')
def unzip_payload(w,g,gr,lab,pub,lift):
 scope,obj=access(w,g,lab,pub);entry=gr['grants'][lab];need(entry['scope']==scope==gr['context']['source_artifacts'][lab]and set(entry)=={'scope','data_key'},'rekey scope mismatch');key=t.dec64(entry['data_key']);need(len(key)==32,'invalid granted data key')
 # Authenticate the ORIGINAL tag+AAD with the original AESGCM library, not a remux/reconstruction.
 raw=t.AESGCM(key).decrypt(t.dec64(obj['nonce']),t.dec64(obj['ciphertext']),t.canonical(obj['header']));del obj,key
 with zipfile.ZipFile(io.BytesIO(raw))as z:
  arr=z.infolist();need(len(arr)<15000 and len({i.filename for i in arr})==len(arr)and sum(i.file_size for i in arr)<8*1024**3,'inner compressed contents cap')
  for i in arr:
   ps=PurePosixPath(i.filename);need(not ps.is_absolute() and '..'not in ps.parts and '\\'not in i.filename and i.file_size<MAX_MEMBER and stat.S_IFMT(i.external_attr>>16)in(0,stat.S_IFREG)and not i.is_dir(),'invalid native member')
   if lab=='lock' and i.filename=='v12-store/.run.lock':
    need(i.file_size==0 and i.CRC==0,'unexpected nonempty input lock marker');continue
   dest=lift(i.filename)
   if dest is None:continue
   need(dest.resolve().is_relative_to(w.resolve()),'unsafe target');dest.parent.mkdir(mode=0o700,exist_ok=True,parents=True)
   with z.open(i)as r0,dest.open('xb')as f:shutil.copyfileobj(r0,f,2**20)
def package(ad,w,pub,tool):
 g,c=pin(ad);update(g,w);gr=waitg(g,w);S=w/'v12-store';D=w/'aggregate';worker=w/'worker';ctrl=w/'packaging';ctrl.mkdir(mode=0o700);out=w/'output';out.mkdir(mode=0o700);log=ctrl/'package.log';sys.path.insert(0,str(tool.parent.resolve()));import v1
 def getstore(n):
  need(n=='v12-store/snapshots/v12-input.json'or reg('v12-store/objects/'+hpat,n),'old input carries unexpected state');return w/n
 unzip_payload(w,g,gr,'lock',pub,getstore);mf=S/'snapshots/v12-input.json';need(r.digest(mf)==g['source_v12_manifest_sha256'],'old frozen manifest differs');m=r.read(mf);lo,hi=g['output_ordinals'];need(m['verified']==0 and m['missing']==[[lo,hi]]and m['job_sha256']==g['source_v12_job_sha256'],'source lock not empty/full range')
 r.run(log,[sys.executable,tool,'restore',S,D,'v12-input',g['source_v12_manifest_sha256']]);jo=v1.load_job(D);sp=jo['spec'];need(sp['stage']=='V1.2'and sp['execution_policy']=='github_actions_only'and not sp.get('synthetic_fixture')and sp['episode']==g['episode']and sp['scene']==g['scene']and sp['output_ordinals']==[lo,hi]and sp['resolution']==[720,1280]and sp['resolution_policy']=='family_four_owner_720_20270101'and jo['files'][sp['v11_lock']]==g['stock_v11_lock_sha256']and jo['style_state']['contract_sha256']==g['contract_sha256']and r.digest(D/'job.json')==g['source_v12_job_sha256'],'scene lock/family/owner profile does not match')
 files=set(jo['files'])|{'job.json','runner-binding.json','runner-receipt.json'}
 def getraw(n):
  if n=='controller/full-scene-runner-plan.json':return ctrl/'full-scene-runner-plan.json'
  if not n.startswith('restored/'):return None
  z=n[len('restored/'):]
  if z in files:return worker/z
  if reg(r'chunks/[0-9]{8}-[0-9]{8}-[0-9a-f]{12}/(?:render_[0-9]{8}\.png|receipt\.json)',z):return worker/z
  # Ignore logs and original controller decisions. Only frozen worker inputs/actual raw/receipts used.
  return None
 unzip_payload(w,g,gr,'raw',pub,getraw);gr.clear()
 plan=ctrl/'full-scene-runner-plan.json';pp=r.read(plan);b=r.read(worker/'runner-binding.json');rr=worker/'runner-receipt.json';rh=r.digest(rr);need(rh==g['source_runner_receipt_sha256']and r.digest(worker/'job.json')==g['source_v12_job_sha256']and b['job_sha256']==g['source_v12_job_sha256']and b['plan_sha256']==r.digest(plan)and not b['fixture_test_only']and b['shard']=='shard-01'and b['anchor']==lo and b['core']==[[lo,hi]]and pp['shards']=={'shard-01':{'anchor':lo,'core':[[lo,hi]]}},'prior native/plan/witness scope differs')
 original=g['source_context'];japi=r.read(w/'job-api.json');ra=r.read(w/'raw-api.json');ctx={'repository':REPO,'workflow_commit':original['workflow_commit'],'run_id':int(original['run_id']),'run_attempt':int(original['run_attempt']),'job_id':japi['id'],'job_key':original['job'],'runner_name':japi['runner_name']};need(b['run']==ctx and r.read(rr)['binding']==b,'source binding not actual completed provider')
 # Keep evidence adjacent to stock results file for runner_policy.ref().
 for src,dest in ((w/'job-api.json',ctrl/'provider-job.json'),(w/'raw-api.json',ctrl/'provider-raw-artifact.json')):v1.copy_verified(src,dest,r.digest(src))
 def ref(n):return {'path':n,'sha256':r.digest(ctrl/n)}
 res={'schema':1,'fixture_test_only':False,'plan_sha256':r.digest(plan),'root_id':pp['capacity']['root_id'],'jobs':{'shard-01':{'provider':'github_actions','status':japi['status'],'conclusion':japi['conclusion'],'run':ctx,'receipt_sha256':rh,'provider_readback_evidence':ref('provider-job.json'),'artifact_readback_evidence':ref('provider-raw-artifact.json')}}};results=ctrl/'provider-results.json';r.record(results,res)
 r.run(log,[sys.executable,tool,'runner-aggregate',D,plan,results,worker]);act=v1.plan(D,deep=True);need(act['verified']==hi-lo+1 and not act['missing'],'actual aggregate incomplete')
 pic=w/'picture';r.run(log,[sys.executable,tool,'picture',D,pic]);pr=r.read(pic/'picture-receipt.json');need(pr['frames']==hi-lo+1 and pr['fps']=='30/1'and pr['size']==[720,1280]and pr['output_ordinals']==[lo,hi]and pr['job_sha256']==g['source_v12_job_sha256']and pr['scene_video_sha256']==r.digest(pic/'scene-mute.mp4'),'stock picture receipt differs')
 # Frame hashes and provenance parentage, no new images or unaudited episode composite.
 chunks=sorted((D/'chunks').iterdir());need(chunks and all(q.is_dir()for q in chunks),'aggregate chunks absent')
 origin_files=[]
 for i,ch in enumerate(chunks):
  for n in ('runner-evidence.json','receipt.json'):
   refname='aggregate-'+str(i)+'-'+n;v1.copy_verified(ch/n,pic/refname,r.digest(ch/n));origin_files.append({'path':refname,'sha256':r.digest(pic/refname)})
 for n in ('provider-results.json','provider-job.json','provider-raw-artifact.json','full-scene-runner-plan.json'):v1.copy_verified(ctrl/n,pic/n,r.digest(ctrl/n))
 scope={'current_packer':c,'source_renderer':original,'source_job_id':g['source_job_id'],'episode':g['episode'],'scene':g['scene'],'output_ordinals':[lo,hi],'frame_count':hi-lo+1,'stock_picture_receipt_sha256':r.digest(pic/'picture-receipt.json'),'scene_mp4_sha256':r.digest(pic/'scene-mute.mp4'),'scene_mp4_bytes':(pic/'scene-mute.mp4').stat().st_size,'source_v12_job_sha256':g['source_v12_job_sha256'],'source_v12_manifest_sha256':g['source_v12_manifest_sha256'],'source_v11_lock_sha256':g['stock_v11_lock_sha256'],'stock_provider_results_sha256':r.digest(results),'source_artifact_ids':{n:q['id']for n,q in g['artifacts'].items()},'stock_aggregate_frame_evidence':origin_files,'status':'Provider-verified complete muted whole-scene video; independent scene viewing, audio and full episode remain separate.'};r.record(pic/'package-provenance.json',scope)
 r.encrypt_checkpoint(w,out/'scene-picture-private.enc',pub,'scene-picture-private',lambda z:z.parts[0]=='picture' and z.name!='encode.log');r.record(out/'public-picture-receipt.json',{**scope,'encrypted_deliverable_sha256':r.digest(out/'scene-picture-private.enc')})
if __name__=='__main__':
 os.umask(0o077);mode=sys.argv[1];a,w,p,u=map(lambda z:Path(z).resolve(),sys.argv[2:6]);T=Path(os.environ['RUNNER_TEMP']).resolve();need(w!=T and w.is_relative_to(T),'disposable runner storage only')
 if mode=='challenge':key(a,w,p)
 elif mode=='picture':package(a,w,p,u)
 elif mode=='failure':
  # Exact stock adapter log only. Never include arbitrary keys, secrets, worker, inputs or raw frame files.
  g,c=pin(a);log=w/'packaging/package.log';need(log.is_file() and not log.is_symlink() and log.stat().st_size<=2000000,'no eligible packager diagnostic');out=w/'output';out.mkdir(exist_ok=True,mode=0o700);r.encrypt_checkpoint(w,out/'packager-diagnostic-private.enc',p,'packager-diagnostic-private',lambda q:q.as_posix()=='packaging/package.log')
 else:raise ValueError('invalid phase')
