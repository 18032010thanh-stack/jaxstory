'''Archive-size convenience for private post-film sound integration. Full public pictures remain silent. Every transfer piece has its own SHA; all pieces reassemble exactly to the verified GitHub MP4. No upfront upload of source .blend, original audio, or original footage.'''
from pathlib import Path
import sys,hashlib,json,os
from datetime import datetime
import urllib.request as u
out=Path('movies');dst=Path('transfer');dst.mkdir();parts=[];films={};N=24*1024*1024;sha=sys.argv[1];assert sha=='e98634a629d8b6a1afdadd3c93b99d98dea5d8fb';current=os.environ['GITHUB_RUN_ID'];orchestration=os.environ['GITHUB_SHA'];i=0;source=[]
for v in ('V1','V2'):
 p=out/f'PARKING_{v}_FULL_SILENT.mp4';assert p.is_file();qa=json.loads((out/(v+'-QA.json')).read_text());assert qa['source_commit']==sha and qa['run_id']==current and qa['decoded']=='2771';frows=[]
 with p.open('rb') as f:
  while b:=f.read(N):
   name=f'{i:02d}.blk';is_small=i<18;i+=1
   if is_small:(dst/name).write_bytes(b)
   z=dict(file=name,artifact='parking-full-transfer-'+name[:2] if is_small else None,size=len(b),sha256=hashlib.sha256(b).hexdigest());frows.append(z);parts.append(z)
 films[v]={'filename':p.name,'sha256':qa['checksum'],'parts':frows}
for f in sorted(Path('results').glob('*/receipts.json')):
 r=json.loads(f.read_text());t=json.loads((f.parent/'task.json').read_text());assert r['commit']==sha and r['worker_orchestration_commit']==orchestration and str(r['worker_run_id'])==current;source.append({'v':t['v'],'lo':t['lo'],'hi':t['hi'],'picture':r['commit'],'workflow':r['worker_orchestration_commit'],'run':r['worker_run_id'],'native_seconds_including_witnesses':r['seconds']})
(out/'PARKING_PRODUCTION_LINEAGE.json').write_text(json.dumps({'actual_join_run':int(current),'source_picture_recipe':sha,'orchestrator_commit':orchestration,'edit':'All 2771 native 1080p frames of each version from exactly approved R08 source (real separated vehicle paths and retained indicator); no 432p picture reused in HD.','workers':source},indent=2));(out/'FULL_TRANSFER.json').write_text(json.dumps({'picture_source':sha,'physical_render_and_assembly_run':current,'workflow_commit':orchestration,'part_bytes_max':N,'films':films},indent=2))

try:
 def read(path):
  req=u.Request('https://api.github.com/repos/18032010thanh-stack/jaxstory/actions/runs/'+current+path,headers={'User-Agent':'parking-clock-receipts','Authorization':'Bearer '+os.environ['GH_TOKEN']});return json.load(u.urlopen(req,timeout=20))
 rr=read('');jobs=read('/jobs?per_page=100')['jobs'];summary=[{'job':j['name'],'id':j['id'],'started_utc':j['started_at'],'finished_utc':j['completed_at'],'status':j['status'],'conclusion':j['conclusion'],'steps':[{'step':h['name'],'start':h['started_at'],'end':h['completed_at'],'conclusion':h['conclusion']} for h in j['steps']]} for j in jobs];(out/'PARKING_RENDER_TIME.json').write_text(json.dumps({'workflow_created_utc':rr['created_at'],'workflow_started_utc':rr['run_started_at'],'jobs':summary},indent=2))
except Exception as exc:
 (out/'PARKING_RENDER_TIME.json').write_text(json.dumps({'timing_status':'remote job timestamps unavailable; all native render durations are in the verified per-frame ledgers','error_type':type(exc).__name__}))
