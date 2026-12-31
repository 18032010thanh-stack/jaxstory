'''Recover only absent approved ranges and join the two real 60 Hz native pictures. A two-range edit decision list deliberately keeps working R05 footage. Original picture revision, corrective picture revision, runner, overlap and archive hashes are verified independently.''' 
import hashlib,json,os,re,shutil,subprocess as sp,sys,tempfile,urllib.request as u,zipfile
from pathlib import Path
from urllib.parse import urlsplit
root=Path(os.environ.get('GITHUB_WORKSPACE','.')).resolve();repo='18032010thanh-stack/jaxstory';branch='episode/parking-v1-v2-20261231';api='https://api.github.com/repos/'+repo+'/actions';token=os.environ['GH_TOKEN'];current=int(os.environ['GITHUB_RUN_ID']);ctl=root/'controller/episodes/parking';cfg=json.loads((ctl/'HYBRID_REQUEST.json').read_text());H={};assert os.environ['GITHUB_REPOSITORY']==repo
versions=tuple(cfg.get('versions',['V1','V2']));assert versions and len(set(versions))==len(versions) and set(versions)<={'V1','V2'}
base=cfg['base'];patch=cfg['patch'];assert all(re.fullmatch('[a-f0-9]{40}',spec['sha']) for spec in (base,patch));assert base['sha']!=patch['sha']
class Safe(u.HTTPRedirectHandler):
 def redirect_request(self,req,fp,code,msg,headers,newurl):
  z=super().redirect_request(req,fp,code,msg,headers,newurl)
  if z and urlsplit(req.full_url).netloc!=urlsplit(newurl).netloc:z.remove_header('Authorization')
  if z:assert z.full_url.startswith('https://')
  return z
opener=u.build_opener(Safe());
def req(path):return u.Request(api+path,headers={'Authorization':'Bearer '+token,'User-Agent':'parking-native-hash-verifier','Accept':'application/vnd.github+json'})
def get(path):return json.load(opener.open(req(path),timeout=60))
def run(r):
 if r not in H:H[r]=get('/runs/'+str(r));assert H[r]['head_branch']==branch
 return H[r]
def plan():
 expected={};ranges={'review':[1,311,521,812,1020,1280,1589,1878,2073,2275],'patch':[2275,2474,2580,2772]}
 for mode,spc in [('review',base),('patch',patch)]:
  for v in versions:
   for i,(a,b) in enumerate(zip(ranges[mode],ranges[mode][1:])):expected[(mode,v,i)]=dict(v=v,id=i,mode=mode,lo=a,hi=b-1,spp=2,w=432,source=spc['sha'])
 return expected
expected=plan();allow_files={'receipts.json','task.json','chunk.mkv','before.png','identity.png','last.png'}
def harvest(extra=False):
 found={};live=[]
 for mode,spc in [('review',base),('patch',patch)]:
  ids=list(dict.fromkeys([int(spc['run'])]+list(map(int,spc.get('aux',[])))));orig=run(ids[0]);assert orig['head_sha']==spc['sha'] and orig['path'].split('@')[0]=='.github/workflows/parking-eval.yml'
  ids+=([current] if extra else [])
  for ix,rid in enumerate(ids):
   j=run(rid)
   if ix>0:assert j['path'].split('@')[0] in ('.github/workflows/parking-recover.yml','.github/workflows/parking-hybrid.yml')
   for a in get('/runs/'+str(rid)+'/artifacts?per_page=100')['artifacts']:
    if a['expired']:continue
    m=re.fullmatch(r'pk-'+mode+r'-(V[12])-(\d+)',a['name']);
    if not m:continue
    k=(mode,m[1],int(m[2]));
    if k in expected and k not in found:found[k]=(a,rid,j['head_sha'])
   if j['status']!='completed' and rid!=current:
    data=get('/runs/'+str(rid)+'/jobs?per_page=100')['jobs'];
    for job in data:
     if job['status']=='completed':continue
     m=re.fullmatch((re.escape(mode) if rid==int(spc['run']) else '(?:recover|hybrid '+re.escape(mode)+')')+r' - (V[12]) - (\d+)',job['name']);
     if m:live.append((mode,m[1],int(m[2])))
 return found,set(live)
if sys.argv[1]=='plan':
 found,live=harvest();missing=set(expected)-set(found);unfinished=sorted(missing&live);assert not unfinished,('existing corresponding render still active; do not duplicate',unfinished);todo=sorted(missing)
 for r in (base,patch):assert run(int(r['run']))['status']=='completed' or not any(expected[k]['source']==r['sha'] for k in todo), 'source batch not yet terminal; do not duplicate missing packets'
 tasks=[expected[k] for k in todo];print(len(expected),'distinct original derived ranges, ready',len(found),'; missing',todo)
 with open(os.environ['GITHUB_OUTPUT'],'a') as f:f.write('do_repair='+str(int(bool(tasks)))+'\nv1='+str(int('V1' in versions))+'\nv2='+str(int('V2' in versions))+'\nmatrix='+json.dumps({'include':tasks or [next(iter(expected.values()))]},separators=(',',':'))+'\n')
elif sys.argv[1]=='provenance':
 t=json.loads(os.environ['EP_TASK']);p=Path(os.environ['RUNNER_TEMP'])/'parking/render/receipts.json';e=json.loads(p.read_text());assert e['run']==str(current) and e['commit']==t['source'];e['actual_worker_run']=current;e['orchestrator_commit']=os.environ['GITHUB_SHA'];p.write_text(json.dumps(e,separators=(',',':')))
elif sys.argv[1]=='seal':
 from PIL import Image,ImageChops,ImageStat
 found,_=harvest(extra=True);assert set(found)==set(expected),(set(expected)-set(found));scratch=Path('parts');scratch.mkdir();out=Path('movies');out.mkdir();lineage=[]
 for k,(a,rid,worker_sha) in sorted(found.items()):
  name=a['name'];aid=int(a['id']);d=scratch/name;d.mkdir();t=expected[k]
  with tempfile.TemporaryFile() as tmp:
   with opener.open(req('/artifacts/'+str(aid)+'/zip'),timeout=180) as src:shutil.copyfileobj(src,tmp)
   tmp.seek(0);dig=hashlib.file_digest(tmp,'sha256').hexdigest();assert not a.get('digest') or a['digest']=='sha256:'+dig;tmp.seek(0)
   with zipfile.ZipFile(tmp) as z:
    assert set(z.namelist())==allow_files
    for f in allow_files:
     with z.open(f) as src,(d/f).open('wb') as dst:shutil.copyfileobj(src,dst)
  actual=json.loads((d/'task.json').read_text());e=json.loads((d/'receipts.json').read_text());assert all(actual[x]==t[x] for x in ('id','v','mode','lo','hi','w','spp'));assert e['run']==str(rid) and e['commit']==t['source'] and e['spp']==2 and e['size']==[432,768] and e['version']==t['v'] and e['renderer']=='Blender 4.3.2 Cycles CPU/OIDN'
  lineage.append({'task':t,'picture_sha':e['commit'],'actual_worker_run':rid,'orchestration_commit':worker_sha,'artifact_id':aid,'artifact_archive_sha256':dig})
 def match(a,b):
  with Image.open(a) as x, Image.open(b) as y:assert x.size==y.size==(432,768);return max(ImageStat.Stat(ImageChops.difference(x.convert('RGB'),y.convert('RGB'))).rms)
 sig=cfg.get('indicator');sig_info=None
 if sig is not None:
  assert 'V1' in versions and re.fullmatch('[a-f0-9]{40}',sig['sha']);sr=int(sig['run']);assert run(sr)['head_sha']==sig['sha'] and run(sr)['path'].split('@')[0]=='.github/workflows/parking-eval.yml'
  a,=[x for x in get('/runs/'+str(sr)+'/artifacts?per_page=100')['artifacts'] if x['name']=='pk-signal-V1-0' and not x['expired']];sigdir=scratch/'indicator';sigdir.mkdir()
  with tempfile.TemporaryFile() as tmp:
   with opener.open(req('/artifacts/'+str(a['id'])+'/zip'),timeout=180) as inp:shutil.copyfileobj(inp,tmp)
   tmp.seek(0);dig=hashlib.file_digest(tmp,'sha256').hexdigest();assert not a.get('digest') or a['digest']=='sha256:'+dig;tmp.seek(0)
   with zipfile.ZipFile(tmp) as z:
    assert set(z.namelist())==allow_files
    for f in allow_files:
     with z.open(f) as inp,(sigdir/f).open('wb') as outf:shutil.copyfileobj(inp,outf)
  task=json.loads((sigdir/'task.json').read_text());assert all(task[k]==v for k,v in dict(id=0,v='V1',mode='signal',lo=385,hi=421,w=432,spp=2).items());srec=json.loads((sigdir/'receipts.json').read_text());assert srec['picture_source_commit']==srec['worker_orchestration_commit']==srec['commit']==sig['sha'] and str(sr)==str(srec['worker_run_id'])==str(srec['run']) and srec['size']==[432,768] and srec['spp']==2 and srec['renderer']=='Blender 4.3.2 Cycles CPU/OIDN'
  sigseq=[x for x in srec['ordinals_1_based'] if 385<=x[0]<=421];assert [x[0] for x in sigseq]==list(range(385,422));sig_info={'actual_worker_run':sr,'source_commit':sig['sha'],'artifact':int(a['id']),'artifact_archive_sha256':dig,'native_camera':sigseq[0][4]};assert all(x[4]==sigseq[0][4] for x in sigseq)
 depart=cfg.get('departure');route_packets={}
 if depart is not None:
  assert re.fullmatch('[a-f0-9]{40}',depart['sha']);driver_run=int(depart['run']);assert run(driver_run)['head_sha']==depart['sha'] and run(driver_run)['path'].split('@')[0]=='.github/workflows/parking-eval.yml'
  avail={a['name']:a for a in get('/runs/'+str(driver_run)+'/artifacts?per_page=100')['artifacts'] if not a['expired']}
  limits={'V1':[(343,384),(422,453)],'V2':[(343,453)]}
  for v in versions:
   route_packets[v]=[]
   for index,(lo,hi) in enumerate(limits[v]):
    name='pk-sedan-'+v+'-'+str(index);a=avail[name];rd=scratch/name;rd.mkdir()
    with tempfile.TemporaryFile() as tmp:
     with opener.open(req('/artifacts/'+str(a['id'])+'/zip'),timeout=180) as inp:shutil.copyfileobj(inp,tmp)
     tmp.seek(0);dig=hashlib.file_digest(tmp,'sha256').hexdigest();assert not a.get('digest') or a['digest']=='sha256:'+dig;tmp.seek(0)
     with zipfile.ZipFile(tmp) as zz:
      assert set(zz.namelist())==allow_files
      for f in allow_files:
       with zz.open(f) as inp,(rd/f).open('wb') as outp:shutil.copyfileobj(inp,outp)
    task=json.loads((rd/'task.json').read_text());assert all(task[k]==val for k,val in dict(id=index,v=v,mode='sedan',lo=lo,hi=hi,w=432,spp=2).items());rec=json.loads((rd/'receipts.json').read_text());assert rec['picture_source_commit']==rec['worker_orchestration_commit']==rec['commit']==depart['sha'] and str(driver_run)==str(rec['worker_run_id'])==str(rec['run']) and rec['size']==[432,768] and rec['spp']==2 and rec['renderer']=='Blender 4.3.2 Cycles CPU/OIDN'
    rr=[e for e in rec['ordinals_1_based'] if lo<=e[0]<=hi];assert [e[0] for e in rr]==list(range(lo,hi+1));route_packets[v].append({'lo':lo,'hi':hi,'dir':str(rd),'rows':rr,'proof':{'artifact':a['id'],'artifact_archive_sha256':dig,'actual_worker_run':driver_run,'source_commit':depart['sha'],'changed_recipe_1_based':[lo,hi],'reused_cameras':sorted(set(v[4] for v in rr))}})
 for v in versions:
  segs=sorted((r for r in lineage if r['task']['v']==v),key=lambda r:r['task']['lo']);expected_next=1;ledger=[];seams=[];ls=[];first=None;prev=None
  for i,r in enumerate(segs):
   t=r['task'];d=scratch/f"pk-{t['mode']}-{v}-{t['id']}";assert t['lo']==expected_next;expected_next=t['hi']+1;ls.append(d/'chunk.mkv');raw=json.loads((d/'receipts.json').read_text())['ordinals_1_based'];seq=[x for x in raw if t['lo']<=x[0]<=t['hi']];assert [x[0] for x in seq]==list(range(t['lo'],t['hi']+1))
   if sig_info and v=='V1' and t['lo']==311:
    from insert_lossless import splice
    assert t['hi']==520 and match(d/'identity.png',sigdir/'identity.png')<=1.0;sub=scratch/'V1-311-520-edited.mkv';proof=splice(ls[-1],sigdir/'chunk.mkv',sigdir/'before.png',sub);ls[-1]=sub;sig_info['replacement_rgb_proof']=proof;seq=seq[:385-311]+sigseq+seq[422-311:];assert [x[0] for x in seq]==list(range(311,521))
   if depart and t['lo']==311:
    from insert_lossless import splice
    for pn,pak in enumerate(route_packets[v]):
     a,b=pak['lo'],pak['hi'];rr=pak['rows'];sd=Path(pak['dir']);assert match(d/'identity.png',sd/'identity.png')<=1.0;sub=scratch/f'{v}-311-520-departure-{pn}.mkv';pz=splice(ls[-1],sd/'chunk.mkv',sd/'before.png',sub,start=a,stop=b,require_all_changed=False);ls[-1]=sub;pak['proof']['exact_rgb_check']=pz;seq=seq[:a-311]+rr+seq[b-310:];assert [z[0] for z in seq]==list(range(311,521))
   ledger+=seq
   if first is None:first=d
   if prev is not None:
    ident=match(first/'identity.png',d/'identity.png');boundary=match(prev/'last.png',d/'before.png');assert max(ident,boundary)<=1.0,(v,t['lo'],ident,boundary);seams.append([t['lo'],ident,boundary])
   prev=d
  assert expected_next==2772 and [x[0] for x in ledger]==list(range(1,2772));(out/(v+'-frame-receipts.jsonl')).write_text(''.join(json.dumps(r)+'\n' for r in ledger));lst=out/(v+'.list');lst.write_text(''.join("file '"+str(x.resolve())+"'\n" for x in ls));movie=out/f'PARKING_{v}_REVIEW_SILENT.mp4'
  sp.run(['ffmpeg','-nostdin','-v','error','-f','concat','-safe','0','-i',str(lst),'-vf','settb=1/60000,setpts=N*1000','-r','60','-force_key_frames','expr:eq(n,0)+eq(n,310)+eq(n,520)+eq(n,811)+eq(n,1279)+eq(n,1588)+eq(n,1877)+eq(n,2274)+eq(n,2579)','-c:v','libx264','-crf','17','-preset','fast','-pix_fmt','yuv420p','-an','-movflags','+faststart','-video_track_timescale','60000',str(movie)],check=True);lst.unlink();pr=json.loads(sp.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-of','json',str(movie)]))['streams'][0];assert pr['nb_read_frames']=='2771' and pr['avg_frame_rate']=='60/1';
  (out/(v+'-QA.json')).write_text(json.dumps({'mode':'review','decoded':pr['nb_read_frames'],'dimensions':[432,768],'run_id':str(current),'source_commit':(depart['sha'] if depart else sig['sha'] if sig_info and v=='V1' else patch['sha']),'earlier_source_commit_until_native_f2274_except_listed_insert':base['sha'],'indicator_override':(sig_info if v=='V1' else None),'departure_lane_1_based':([z['proof'] for z in route_packets[v]] if depart else None),'native_frame_range':[1,2771],'seams':seams,'checksum':hashlib.sha256(movie.read_bytes()).hexdigest()},indent=2))
 # Timing sources are actual GitHub-side steps and renderer receipts, not a token/credit estimate. Run-start lag includes dependency wait when no separate queue timestamp exists.
 from datetime import datetime
 def dt(x):return datetime.fromisoformat(x.replace('Z','+00:00')) if x else None
 def secs(x,y):return round((dt(y)-dt(x)).total_seconds(),3) if x and y else None
 worker_ids=sorted({z['actual_worker_run'] for z in lineage}|({sig_info['actual_worker_run']} if sig_info else set())|({driver_run} if depart else set()));timing=[]
 for rid in worker_ids:
  rr=run(rid);jj=get('/runs/'+str(rid)+'/jobs?per_page=100')['jobs'];rows=[]
  for q in jj:
   if q['status']!='completed':continue
   steps=[{'name':ss['name'],'seconds':secs(ss.get('started_at'),ss.get('completed_at')),'conclusion':ss['conclusion']} for ss in q['steps']];rows.append({'job':q['name'],'job_id':q['id'],'conclusion':q['conclusion'],'actual_start_utc':q.get('started_at'),'actual_finished_utc':q.get('completed_at'),'run_creation_to_job_start_including_dependencies':secs(rr.get('created_at'),q.get('started_at')),'worker_wall_seconds':secs(q.get('started_at'),q.get('completed_at')),'steps':steps})
  timing.append({'run':rid,'created_utc':rr['created_at'],'workflow_started_utc':rr.get('run_started_at'),'jobs':rows})
 (out/'PARKING_RENDER_TIME.json').write_text(json.dumps({'scope':'All completed jobs in the picture runs whose verified packets are used. Overlapping worker seconds are not wall time. Native frame times are recorded independently in the per-frame ledgers. Request tokens/credits not supplied.', 'runs':timing},indent=2))
 (out/'PARKING_PRODUCTION_LINEAGE.json').write_text(json.dumps({'actual_join_run':current,'orchestrator_commit':os.environ['GITHUB_SHA'],'original_recipe':base['sha'],'corrected_recipe':patch['sha'],'edit':'1..2274 original except listed departure lane guards and preserved V1 indicator; 2275..2771 original R06 entry/ID repair','indicator_override':sig_info,'departure_lane_overrides':({v:[rr['proof'] for rr in route_packets[v]] for v in versions} if depart else {}),'shards':lineage},indent=2))
else:raise ValueError(sys.argv[1])
