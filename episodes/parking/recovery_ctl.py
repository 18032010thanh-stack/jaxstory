'''Recover only missing native shards; retain actual source, artifact, worker and orchestrator lineage. Does not accept untrusted filenames, arbitrary URLs, repo ids, branches or renderer substitutions.''' 
import os,re,json,sys,hashlib,tempfile,urllib.request as u,urllib.error,zipfile,shutil,subprocess as sp
from pathlib import Path
repo='18032010thanh-stack/jaxstory';base='https://api.github.com/repos/'+repo+'/actions';work=Path(os.environ.get('GITHUB_WORKSPACE','.')).resolve();ctl=work/'controller/episodes/parking';cfg=json.loads((ctl/'RECOVER_REQUEST.json').read_text());orig=int(cfg['original_run']);rev=cfg['original_picture_sha'];mode=cfg['mode'];assert mode in ('review','full') and re.fullmatch('[0-9a-f]{40}',rev);assert os.environ.get('GITHUB_REPOSITORY',repo)==repo
related=list(dict.fromkeys([orig]+list(map(int,cfg.get('repair_runs',[])))));tk=os.environ['GH_TOKEN'];cur=int(os.environ['GITHUB_RUN_ID']);branch='episode/parking-v1-v2-20261231';origin_wf='.github/workflows/parking-eval.yml';repair_wf='.github/workflows/parking-recover.yml';agent='parking-native-picture-recovery';calls={}
def api(path):
 req=u.Request(base+path,headers={'User-Agent':agent,'Accept':'application/vnd.github+json','Authorization':'Bearer '+tk});return json.load(u.urlopen(req,timeout=60))
def actual(run):
 if run not in calls:calls[run]=api('/runs/'+str(run))
 v=calls[run];assert v['head_branch']==branch and v['path'].split('@')[0]==(origin_wf if run==orig else repair_wf)
 if run==orig:assert v['head_sha']==cfg.get('original_orchestration_sha',rev)
 return v
def jobs(run):return api('/runs/'+str(run)+'/jobs?per_page=100')['jobs']
def artifacts(run):return api('/runs/'+str(run)+'/artifacts?per_page=100')['artifacts']
def plan():
 n=2771;out={}
 for v in ('V1','V2'):
  bounds=[1,311,521,812,1020,1280,1589,1878,2073,2275,2580,2772] if mode=='review' else [1+n*i//12 for i in range(13)]
  for i,(a,b) in enumerate(zip(bounds,bounds[1:])):out[(v,i)]={'v':v,'id':i,'mode':mode,'lo':a,'hi':b-1,'w':432 if mode=='review' else 1080,'spp':2 if mode=='review' else 4}
 return out
expected=plan();authority=actual(orig)
def get_sources(runs):
 found={}
 for run in runs:
  job=actual(run)
  for a in artifacts(run):
   if a['expired']:continue
   m=re.fullmatch(r'pk-'+mode+r'-(V[12])-(\d+)',a['name']);
   if not m:continue
   k=(m[1],int(m[2]));assert k in expected
   if k not in found:found[k]=(a,run,job['head_sha'])
 return found
if sys.argv[1]=='plan':
 found=get_sources(related);subset=cfg.get('subset');join=bool(cfg.get('join'))
 if subset:
  assert not join;eligible=set()
  for job in jobs(orig):
   m=re.fullmatch(mode+r' - (V[12]) - (\d+)',job['name']);
   if m and job['status']=='completed' and job['conclusion'] not in ('success','skipped'):eligible.add((m[1],int(m[2])))
  target={(v,int(i)) for v,i in subset};assert target<=eligible and target<=set(expected)
 else:
  assert join and authority['status']=='completed' and all(actual(r)['status']=='completed' for r in related);target=set(expected)
 missing=sorted(target-set(found));matrix=[expected[k] for k in missing];print('Original run:',orig,'known packets',len(found),'actual missing',missing, 'join',join)
 with open(os.environ['GITHUB_OUTPUT'],'a') as f:
  f.write('matrix='+json.dumps({'include':matrix or [{'id':0,'v':'V1','mode':mode,'lo':1,'hi':1,'w':432,'spp':2}]},separators=(',',':'))+'\ndo_repair='+str(int(bool(matrix)))+'\njoin='+str(int(join))+'\nsource='+rev+'\nmode='+mode+'\n')
elif sys.argv[1]=='provenance':
 p=Path(os.environ['RUNNER_TEMP'])/'parking/render/receipts.json';data=json.loads(p.read_text());assert data['run']==str(cur) and data['commit']==rev;data.update({'picture_source_commit':rev,'worker_orchestration_commit':os.environ['GITHUB_SHA'],'worker_workflow_run':cur,'original_run':orig,'reason':'recover missing bounded picture section; same source and visual recipe'});p.write_text(json.dumps(data,separators=(',',':')))
elif sys.argv[1]=='assemble':
 # Current-run shards are safe after the repair job succeeds, even though the
 # enclosing run is still in progress. No source/raw/private assets requested.
 found=get_sources(related+[cur]);assert set(found)==set(expected),(sorted(set(expected)-set(found)));results=Path('results');results.mkdir();out=[]
 # Do not forward GitHub Authorization header when the download API redirects
 # to its signed third-party blob storage. The redirection itself is authorized.
 class Safe(u.HTTPRedirectHandler):
  def redirect_request(self,req,fp,code,msg,headers,newurl):
   from urllib.parse import urlsplit
   h=super().redirect_request(req,fp,code,msg,headers,newurl)
   if h and urlsplit(req.full_url).netloc!=urlsplit(newurl).netloc:h.remove_header('Authorization')
   if h:assert h.full_url.startswith('https://')
   return h
 opener=u.build_opener(Safe());allow={'receipts.json','task.json','chunk.mkv','before.png','identity.png','last.png'}
 for k,(a,run,csha) in sorted(found.items()):
  aid=int(a['id']);d=results/a['name'];d.mkdir();req=u.Request(base+'/artifacts/'+str(aid)+'/zip',headers={'User-Agent':agent,'Authorization':'Bearer '+tk});
  with tempfile.TemporaryFile() as tmp:
   with opener.open(req,timeout=120) as response:shutil.copyfileobj(response,tmp)
   tmp.seek(0);dig=hashlib.file_digest(tmp,'sha256').hexdigest();specified=a.get('digest');assert not specified or specified=='sha256:'+dig;tmp.seek(0)
   with zipfile.ZipFile(tmp) as z:
    assert set(z.namelist())==allow
    for name in allow:
     with z.open(name) as src,(d/name).open('wb') as dest:shutil.copyfileobj(src,dest)
  receipt=json.loads((d/'receipts.json').read_text());t=json.loads((d/'task.json').read_text());e=expected[k]
  assert receipt['run']==str(run) and receipt['commit']==rev and t['lo']==e['lo'] and t['hi']==e['hi'] and t['w']==e['w'] and t.get('spp',4)==e['spp'];assert t['v']==k[0] and t['id']==k[1] and t['mode']==mode
  out.append({'task':t,'artifact_id':aid,'archive_sha256':dig,'worker_run':run,'picture_recipe':rev,'orchestration_commit':csha})
 # Frozen source's script uses GITHUB_SHA for its picture-source receipt. Invoke it with that exact checked-out source, and record the separate orchestration run/SHA explicitly in addition to the per-shard lineage above.
 root=work/'picture-source';assert sp.check_output(['git','-C',str(root),'rev-parse','HEAD']).decode().strip()==rev
 sp.run([sys.executable,str(root/'episodes/parking/stitch.py')],check=True,env={**os.environ,'GITHUB_SHA':rev});(Path('movies')/'PARKING_PRODUCTION_LINEAGE.json').write_text(json.dumps({'original_picture_run':orig,'original_picture_sha':rev,'assembly_run':cur,'orchestration_commit':os.environ['GITHUB_SHA'],'episodes':out},indent=2))
else:raise ValueError(sys.argv[1])
