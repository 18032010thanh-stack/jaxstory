"""Actual SICK S06 only. No raw content leaves the ephemeral runner; manual provider gates never manufactured by this module."""
import os,json,sys,time,zipfile,hashlib,shutil,re,urllib.request,io,subprocess
from pathlib import Path
import public_v11_runner as r
import transport_probe as c
def need(v,m):
 if not v:raise RuntimeError(m)
def prep(repair,code,tools,pub):
 rt=Path(os.environ['RUNNER_TEMP']).resolve();w=rt/'current-scene';out=rt/'jax-output';b=Path(repair).resolve()
 need(os.environ['GITHUB_ACTIONS']=='true' and os.environ['GITHUB_REPOSITORY']=='18032010thanh-stack/jaxstory','exact active runner required')
 run=subprocess.run([sys.executable,str(b/'prepare_s06_whole03.py'),'--prior',str(rt/'source-bank'),'--source06',str(Path(code).resolve()),'--tools',str(Path(tools).resolve()),'--stage',str(w)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 w.mkdir(exist_ok=True);(w/'prepare.log').write_bytes(run.stdout);need(run.returncode==0,'whole-source scene build failed; see restricted diagnostic')
 sys.path.insert(0,str(b));import check_current;check_current.check(w/'scene');seal(w,out,pub,'preflight',False)
def seal(w,out,pub,phase,v12):
 j=w/'scene';ss=r.read(j/'native.json');con=r.read(j/'contract.json');need(ss['frame_range']==[1041,1206] and ss['resolution']==[720,1280] and len(ss['frames'])==166 and ss['native_sha256']==r.digest(j/'native.blend'),'actual scene scope mismatch');need(len(ss['actor_identities'])==len(con['targets'])==10,'global cast contract incomplete')
 z=r.read(j/('v12-real-166.json' if v12 else 'whole-166-physical.json'));need(len(z['rows'])==166 and all(a['bell_grip']>0 and a['gold_palm']==0 for a in z['rows'][:160]),'active handbell physical gate failed')
 q={'context':r.ctx(),'native_sha256':r.digest(j/'native.blend'),'snapshot_sha256':r.digest(j/'native.json'),'contract_sha256':r.digest(j/'contract.json'),'spec_sha256':r.digest(j/'spec.json'),'source_clock_sha256':r.digest(j/'source-clock.json'),'global_donor_sha256':r.digest(j/'donor.json'),'frames':166,'output_ordinals':[1041,1206],'resolution':[720,1280],'roles':10,'bell_grip_frames':160,'status':'actual scene preparation only; independent exact review required'}
 if v12:q['v11_lock_sha256']=r.digest(j/'v11-lock.json')
 r.record(out/(phase+'-public.json'),q);r.encrypt_checkpoint(w,out/(phase+'-private.enc'),pub,phase+'-private' if v12 else 'prep-private',lambda p:p.parts[0] in {'scene','episode-global-lock'} or p.name=='prepare.log')
def key():
 w=Path(os.environ['RUNNER_TEMP'])/'lock-transport';c.runner_key(w)
def load_prior_job(w,url):
 # Job1 has completed. Root verifies genuine GH job/aggregate and runs official paired review.
 # Reclaim *only* the exact immutable job1 inputs, prior receipt, and genuine stock lock on the new short-lived runner.
 rt=Path(os.environ['RUNNER_TEMP']);T=rt/'lock-transport';k=r.read(T/'public/context.json')['context'];need(all(k[n]==v for n,v in c.envctx().items()),'context mismatch')
 numeric=rt/'prior-witness'/'witness-public-receipt.json';t=r.read(numeric);identity=r.ctx()
 need(t['context']['repository']==identity['repository'] and t['context']['workflow_commit']==identity['workflow_commit'] and t['context']['run_id']==identity['run_id'] and t['context']['run_attempt']==identity['run_attempt'] and t['context']['job']=='complete-source-scene-v11' and t['frame_ordinals']==[1086,1184],'wrong completed V11 receipt')
 basis={'v11_job_sha256':t['job_sha256'],'v11_runner_receipt_sha256':t['runner_receipt_sha256'],'prior_witness_receipt_sha256':r.digest(numeric)};g=r.wait_control(url,'v11-lock-go',basis,maxwait=2700);need(g['decision']=='enter_v12_after_genuine_stock_v11_lock' and g.get('v11_provider_completed') is True,'missing completed actual prior V1.1 acceptance');chunks=g['chunks'];need(1<=len(chunks)<=256,'invalid number of sealed chunks');pieces=[];lim=2097152
 for i,m in enumerate(chunks):
  n=f'v11-lock-{i:03d}.enc';need(m['name']==n and type(m['bytes']) is int and 0<m['bytes']<=lim,'invalid packet');req=urllib.request.Request(url+'/'+n+'?t='+str(time.time_ns()),headers={'Cache-Control':'no-cache'})
  with urllib.request.urlopen(req,timeout=45) as f:data=f.read(lim+1)
  need(len(data)==m['bytes'] and c.digest(data)==m['sha256'],'bad packet bytes');pieces.append(data)
 blob=b''.join(pieces);need(c.digest(blob)==g['ciphertext_sha256'],'wrong whole encrypted packet');raw=c.decrypt(T/'runner-private.pem',blob,{**k,'direction':'sick-s06-v11-stock-handoff'});need(c.digest(raw)==g['package_sha256'],'wrong exact sealed V1.1 inputs');(T/'runner-private.pem').unlink()
 old=w/'prior-scene';old.mkdir(mode=0o700)
 with zipfile.ZipFile(io.BytesIO(raw)) as za:
  nms=za.namelist();need(len(nms)==len(set(nms)) and len(nms)<=600 and sum(it.file_size for it in za.infolist())<=800_000_000 and all(it.file_size<=150_000_000 for it in za.infolist()),'excessive or duplicate input')
  a=za.read('job.json');need(c.digest(a)==t['job_sha256'],'prior frozen job bytes mismatch');j=json.loads(a);closure=j['files'];need(set(nms)==set(closure)|{'job.json','runner-receipt.json','v11-lock.json'},'not exact prior immutable closure')
  for n in nms:
   pp=Path(n);need(not pp.is_absolute() and len(pp.parts)>0 and '..' not in pp.parts and str(pp)==n and chr(92) not in n and pp.suffix.lower() not in {'.pem','.key','.mp4','.wav','.mp3'},'unsafe member')
   data=za.read(n)
   if n in closure:need(c.digest(data)==closure[n],'changed immutable file')
   if n=='runner-receipt.json':need(c.digest(data)==t['runner_receipt_sha256'],'prior receipt mismatch')
   if n=='v11-lock.json':need(c.digest(data)==g['v11_lock_sha256'],'wrong stock V11 lock')
   dst=old/pp;dst.parent.mkdir(exist_ok=True,parents=True);dst.write_bytes(data)
 lock=(old/'v11-lock.json').read_bytes();L=json.loads(lock);need(L['job_sha256']==t['job_sha256'] and L['fixed']['contract_sha256']==r.digest(old/'contract.json') and L['status']=='LOCKED' and L['stage']=='V1.1' and {x['output_ordinal'] for x in L['witness_metadata']}=={1086,1184},'not actual current stock lock');need(len(set(L['reviewers'].values()))==3,'reviewer identities not distinct');return old,lock
def v12prep(code,pub,url,tool):
 rt=Path(os.environ['RUNNER_TEMP']);w=rt/'v12-scene';w.mkdir(mode=0o700);old,lock=load_prior_job(w,url);j=w/'scene';j.mkdir();app=Path(code).resolve();log=w/'prepare.log';src=r.read(old/'job.json');need(src['spec']['stage']=='V1.1','wrong predecessor')
 for n,h in src['files'].items():
  p=old/n;need(not Path(n).is_absolute() and '..' not in Path(n).parts and r.digest(p)==h,'stale predecessor input');dest=j/n;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dest)
 (j/'v11-lock.json').write_bytes(lock)
 sp=r.read(j/'spec.json');sp.update(stage='V1.2',attempt='whole-art-03',v11_lock='v11-lock.json')
 sp['dependencies']=sorted(set(sp['dependencies'])|{'v11-lock.json','source-art-finish.json','v12-real-166.json'});r.record(j/'spec.json',sp)
 # Old signers cannot attest the new native. The stock collector requires the file path, not an old manual PASS.
 for n in ['physical.json','qa-native-proof.json','root-native-proof.json','native.json']:(j/n).unlink()
 r.run(log,['blender','--disable-autoexec','-b',j/'native.blend','-t','4','--python-exit-code','7','-P',app/'finish_scene_v12.py']);r.run(log,['blender','--disable-autoexec','-b',j/'native.blend','-t','4','--python-exit-code','7','-P',app/'s06/source_physics.py','--',j/'v12-real-166.json'])
 # The V1.2 now owns fresh native file bytes. Recompute actual optical, all-active collision, custody, source expression and closure receipts before its single official full-scene native capture.
 b=Path(os.environ['REPAIR']).resolve()
 bl=lambda path,*xs:r.run(log,['blender','--disable-autoexec','-b',j/'native.blend','-t','4','--python-exit-code','7','-P',path,'--',*xs])
 for fn,name in [('s06_true_bell_neighbors.py','source-pose-ranges.json'),('source_physics.py','whole-166-physical.json'),('true_active_sign.py','actual-sign-window.json'),('verify_source_faces.py','source-face-cues.json')]:bl(app/'s06'/fn,j/name)
 bl(app/'s06/cross_actors.py',j/'members.json',j/'actual-cross-actors.json');bl(b/'source_dependency_audit.py',j);bl(b/'probe.py',j/'source-optical-and-custody.json');bl(b/'blanket_contact.py',j/'all-160-quilt-neighbor-clearance.json')
 bl(b/'actual_floor_and_walls.py',j/'actual-floor-and-walls.json')
 sys.path.insert(0,str(b));import check_current;check_current.check(j)
 r.run(log,[sys.executable,tool,'style-collect',j,j/'native.json','--threads','4']);out=w/'output';out.mkdir();seal(w,out,pub,'v12-preflight',True)
def v12freeze(pub,url,tool):
 rt=Path(os.environ['RUNNER_TEMP']);w=rt/'v12-scene';j=w/'scene';out=w/'output';ct=w/'controller';ct.mkdir();b={'native_sha256':r.digest(j/'native.blend'),'snapshot_sha256':r.digest(j/'native.json'),'v11_lock_sha256':r.digest(j/'v11-lock.json'),'contract_sha256':r.digest(j/'contract.json')};g=r.wait_control(url,'v12-preflight-approved',b,maxwait=2400);need(g['decision']=='v12_actual_physical_art_preflight_pass_for_init_only','not approved')
 names={'physical.json','qa-native-proof.json','root-native-proof.json'};need(set(g['files'])==set(g['sha256'])==names,'wrong physical review closure')
 for n in names:
  data=g['files'][n].encode();need(c.digest(data)==g['sha256'][n],'private source proof mismatch');(j/n).write_bytes(data)
 r.run(ct/'init.log',[sys.executable,tool,'init',j]);r.run(ct/'init.log',[sys.executable,tool,'checkpoint',j,w/'store','input-lock']);r.record(out/'v12-input-lock-public.json',{'context':r.ctx(),**b,'job_sha256':r.digest(j/'job.json'),'manifest_sha256':r.digest(w/'store/snapshots/input-lock.json'),'output_ordinals':[1041,1206]});r.encrypt_checkpoint(w,out/'v12-input-lock-private.enc',pub,'v12-input-lock-private',lambda p:p.parts[0] in {'store','controller'})
def failure(pub):
 rt=Path(os.environ['RUNNER_TEMP']);out=rt/'jax-output';out.mkdir(exist_ok=True);tmp=rt/'sick-scene-diag';tmp.mkdir(exist_ok=True)
 for src in ['jax-cast','sick-s06','current-scene','v12-scene']:
  for q in (rt/src).rglob('*'):
   if q.is_file() and q.suffix in ('.log','.private-log','.local-log') and q.stat().st_size<=32_000_000:
    d=tmp/q.relative_to(rt);d.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(q,d)
 for q in (rt/'jax-cast.prepare.log',):
  if q.is_file():shutil.copyfile(q,tmp/q.name)
 r.encrypt_checkpoint(tmp,out/'failure-private.enc',pub,'failure-private',lambda p:True)
if __name__=='__main__':
 os.umask(0o077);{'prep':prep,'key':key,'v12prep':v12prep,'v12freeze':v12freeze,'failure':failure}[sys.argv[1]](*sys.argv[2:])
