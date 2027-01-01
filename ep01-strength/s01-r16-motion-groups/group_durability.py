"""Zero-pixel native recovery, then immediate per-block raw pixels and official group seal."""
import sys,hashlib,json,os,re,time,zipfile,subprocess,shutil
from pathlib import Path
from group_prepare import env,h,read,must,wr,repo
sys.path.insert(0,str(Path.cwd()/'production-v1-system'))
import v1

def slug(g):return 'ep01-r16-'+g
def cli(*a):return subprocess.check_output(['gh','api',*a],timeout=30)
def ensure_binding(j,e,g,scope):
 b=read(j/'runner-binding.json')
 for k,x in {'repository':e['GITHUB_REPOSITORY'],'workflow_commit':e['GITHUB_SHA'],'run_id':int(e['GITHUB_RUN_ID']),'run_attempt':int(e['GITHUB_RUN_ATTEMPT']),'job_key':e['GITHUB_JOB'],'runner_name':e['RUNNER_NAME']}.items():
  must(b['run'][k]==x,'actual current group renderer binding differs')
 must(b['core']==[scope] and b['shard']=='shard-01' and b['anchor']==scope[0] and b['fixture_test_only'] is False and b['job_sha256']==h(j/'job.json'),'wrong group receipt scope')
 return b
def initial(j,p):
 e,plan,g,v=env()
 must(p.name=='ep01-r16-group-proof' and j.name=='native' and p.parent==j.parent.parent and not p.is_relative_to(j) and not j.is_relative_to(p),'unsafe zero-pixel checkpoint parent')
 sf=p/'private-store'/'snapshots'/'before-real-group.json';s=read(sf);files=s['files']
 must(s['job_sha256']==h(j/'job.json') and s['verified']==0 and s['missing']==[v['range']],'before-render exact official snapshot invalid')
 must('Strength_V11_WORKING.blend'in files and 'physical.json'in files and 'fresh-donor.json'in files and 'group-equivalence-proof.json'in files and not any(x.startswith('chunks/')for x in files),'missing source guard bindings before pixels')
 must(not (j/'runner-binding.json').exists() and not list((j/'chunks').glob('*')),'unexpected already produced unapproved frames')
 for n,r in files.items():
  digest=r['sha256'];m=p/'private-store'/'objects'/digest
  must(re.fullmatch('[0-9a-f]{64}',digest) and h(m)==digest and m.stat().st_size==r['bytes'],'wrong official protected object')
 cert=p/'checkpoint-recipient.pem';must(h(cert)==plan['owner_public_recipient']['sha256'],'unexpected current root public certificate')
 out=p/'before-render';out.mkdir()
 arc=p/'group-native.tar';z=p/'group-native.tar.zst'
 subprocess.run(['tar','-C',str(p/'private-store'),'-cf',str(arc),'objects','snapshots'],check=True,timeout=140)
 try:
  with z.open('xb')as f:subprocess.run(['zstd','-q','-T2','-1','-c',str(arc)],stdout=f,check=True,timeout=180)
  cms=out/'owner-native-zero.tar.zst.cms'
  subprocess.run(['openssl','cms','-encrypt','-binary','-aes-256-gcm','-in',str(z),'-outform','DER','-out',str(cms),str(cert)],check=True,timeout=180)
  wr(out/'owner-native-zero-attestation.json',{'group':g,'scope':v['range'],'run_id':int(e['GITHUB_RUN_ID']),'workflow_commit':e['GITHUB_SHA'],
   'job_sha256':h(j/'job.json'),'snapshot_sha256':h(sf),'ciphertext_sha256':h(cms),'ciphertext_bytes':cms.stat().st_size,'before_any_pixels':True})
 finally:
  for f in (arc,z):f.unlink(missing_ok=True)
def scan(j):
 a=v1.load_job(j,verify_tools=True);frames,missing=v1.scan(j,a,deep=True)
 return frames,missing
def raw(j,p,idx):
 e,plan,g,v=env();scope=v['range'];blocks=v['blocks']
 must(1<=idx<=len(blocks),'wrong group block number')
 bind=ensure_binding(j,e,g,scope);start,end=blocks[idx-1]
 prior=p/'readbacks'/'initial.json';must(read(prior)['verified_bytes'] is True,'initial owner-only artifact was not durably verified')
 if idx>1:must(read(p/'readbacks'/f'block-{idx-1:02d}.json')['verified_bytes'] is True,'prior generated pixels not durably verified')
 got,miss=scan(j);must(set(got)==set(range(scope[0],end+1)) and set(miss)==set(range(end+1,scope[1]+1)),'actual contiguous current renderer blocks incomplete/excess')
 if idx==len(blocks):must(read(j/'runner-receipt.json')==v1.runners.seal(bind,{n:q[1]for n,q in got.items()}),'whole group original runner receipt missing')
 else:must(not (j/'runner-receipt.json').exists(),'premature whole renderer seal')
 out=p/f'block-{idx:02d}';out.mkdir()
 parents={got[n][0].parent for n in range(start,end+1)}
 must(len(parents)==1,'only one actual stock committed chunk per authorized generated block')
 src=next(iter(parents));must(re.fullmatch(rf'{start:08d}-{end:08d}-[0-9a-f]{{12}}',src.name),'wrong actual chunk scope')
 d=out/src.name;d.mkdir();rows={}
 for n in range(start,end+1):
  img,data=got[n]
  must(img.name==f'render_{n:08d}.png' and data['width']==1080 and data['height']==1920 and h(img)==data['file_sha256'],'bad official raw file')
  v1.copy_verified(img,d/img.name,data['file_sha256']);rows[str(n)]={'file_sha256':data['file_sha256'],'rgb_sha256':data['decoded_rgb_sha256'],'bytes':data['bytes']}
 receipt=src/'receipt.json';v1.copy_verified(receipt,d/'receipt.json',h(receipt))
 wr(out/'group-block-meta.json',{'group':g,'scope':scope,'block':idx,'actual_block':[start,end],'binding':bind,'frames':rows,'chunk_receipt_sha256':h(receipt),'no_art_or_stage_approval':True})
def export_seal(j,p):
 e,plan,g,v=env();scope=v['range'];got,miss=scan(j);bind=ensure_binding(j,e,g,scope)
 must(set(got)==set(range(scope[0],scope[1]+1)) and not miss and read(j/'runner-receipt.json')==v1.runners.seal(bind,{i:q[1]for i,q in got.items()}),'whole group exact original seal absent')
 exported=p/'group-seal';exported.mkdir()
 for root,names in [(j,('job.json','runner-binding.json','runner-receipt.json','group-equivalence-proof.json')),(p,('plan.json','runner-proof.json','actual-provider-readback.json','job-provider-readback.json'))]:
  for n in names:v1.copy_verified(root/n,exported/n,h(root/n))
 docs={}
 for n in ['initial',*[f'block-{i:02d}'for i in range(1,len(v['blocks'])+1)]]:
  ref=p/'readbacks'/f'{n}.json';d=read(ref)
  must(d['verified_bytes'] is True and d['group']==g and d['run_id']==int(e['GITHUB_RUN_ID']) and d['scope']==scope,'prior actual external group readback not present')
  docs[n]=d
 wr(exported/'group-external-raw-artifacts.json',{'group':g,'scope':scope,'raw_generated_files_require_independent_after_job_QA':True,'complete_actual_external_group_scene_raw':docs,'no_art_or_stage_approval':True})
def emergency(j,p):
 """Actual already committed renderer failure fallback only. No pixels created here."""
 e,plan,g,v=env();scope=v['range']
 bind=ensure_binding(j,e,g,scope);got,miss=scan(j)
 if not got:
  print('No official current raw frames were committed; no emergency artifact.');return
 must(set(got)<=set(range(scope[0],scope[1]+1)) and set(got)==set(range(scope[0],max(got)+1)),'unexpected committed emergency scope')
 out=p/'emergency-raw';out.mkdir()
 rows={};chunk_names=set()
 for n,(img,r) in sorted(got.items()):
  must(img.name==f'render_{n:08d}.png' and r['width']==1080 and r['height']==1920 and h(img)==r['file_sha256'],'unsafe emergency raw member')
  d=out/img.parent.name;d.mkdir(exist_ok=True)
  v1.copy_verified(img,d/img.name,r['file_sha256'])
  if img.parent.name not in chunk_names:
   source=img.parent/'receipt.json';v1.copy_verified(source,d/'receipt.json',h(source));chunk_names.add(img.parent.name)
  rows[str(n)]={'file_sha256':r['file_sha256'],'rgb_sha256':r['decoded_rgb_sha256'],'bytes':r['bytes']}
 wr(out/'emergency-group-raw-meta.json',{'group':g,'scope':scope,'binding':bind,'actual_committed_count':len(got),'frame_ordinals':sorted(got),'frames':rows,'receipt_chunks':sorted(chunk_names),'status':'current actual verified committed raw failure fallback only, still FAILURE; no stage/carry/art approval'})
 print('Preserved',len(got),'actually committed raw frames; external readback still required; original failure remains.')
def readback(p,part,id):
 e,plan,g,v=env();scope=v['range']
 readbacks=p/'readbacks';readbacks.mkdir(exist_ok=True)
 if part=='initial':out=p/'before-render';name=slug(g)+'-zero-pixel-native-ciphertext'
 elif part=='seal':out=p/'group-seal';name=slug(g)+'-official-whole-group-seal-NOT-FINAL'
 elif part=='emergency':out=p/'emergency-raw';name=slug(g)+'-emergency-committed-raw-NOT-FINAL'
 else:
  must(re.fullmatch(r'block-0[1-3]',part),'unexpected group raw block name')
  out=p/part;name=slug(g)+'-'+part+'-raw-PNG-NOT-FINAL'
 local={x.relative_to(out).as_posix():(h(x),x.stat().st_size)for x in out.rglob('*')if x.is_file()}
 if part=='initial':
  must(set(local)=={'owner-native-zero.tar.zst.cms','owner-native-zero-attestation.json'},'wrong restricted protected checkpoint members')
  a=read(out/'owner-native-zero-attestation.json');must(a['ciphertext_sha256']==local['owner-native-zero.tar.zst.cms'][0] and a['scope']==scope and a['before_any_pixels'] is True,'wrong exact protected content')
 elif part=='emergency':
  m=read(out/'emergency-group-raw-meta.json');must(m['group']==g and m['scope']==scope and m['actual_committed_count']==len(m['frame_ordinals']) and m['actual_committed_count']>0 and m['frame_ordinals']==list(range(scope[0],max(m['frame_ordinals'])+1)) and max(m['frame_ordinals'])<=scope[1],'unsafe emergency metadata')
  must(len(local)==m['actual_committed_count']+len(m['receipt_chunks'])+1 and len([x for x in local if x.endswith('.png')])==m['actual_committed_count'] and all(x.endswith(('.png','.json'))for x in local),'unsafe emergency output whitelist')
 elif part=='seal':
  must(len(local)==9 and all(k.endswith('.json')for k in local),'unsafe final group seal payload')
 else:
  n=int(part[-2:]);l,r=v['blocks'][n-1];m=read(out/'group-block-meta.json')
  must(m['group']==g and m['actual_block']==[l,r] and len(local)==r-l+3 and len([k for k in local if k.endswith('.png')])==r-l+1 and all(k.endswith(('.png','.json'))for k in local),'unsafe generated block member set')
 ep=f'repos/{repo}/actions/artifacts/{id}';z0=p/f'{part}-readback.zip'
 for _ in range(12):
  try:
   d=json.loads(cli(ep))
   must(d['id']==id and d['name']==name and not d['expired'] and d['workflow_run']['id']==int(e['GITHUB_RUN_ID']) and d['workflow_run']['head_sha']==e['GITHUB_SHA'],'wrong current group actual GitHub artifact')
   with z0.open('wb')as f:subprocess.run(['gh','api',ep+'/zip'],stdout=f,stderr=subprocess.DEVNULL,check=True,timeout=100)
   sha=h(z0);must(d['digest']=='sha256:'+sha and d['size_in_bytes']==z0.stat().st_size,'wrong external exact raw archive')
   with zipfile.ZipFile(z0)as z:
    must(len(z.namelist())==len(local) and set(z.namelist())==set(local),'wrong external archive member scope')
    for n,(s,sz) in local.items():
     q=z.getinfo(n);must(not q.is_dir() and q.file_size==sz,'external archive file length mismatch')
     with z.open(n)as f:must(hashlib.file_digest(f,'sha256').hexdigest()==s,'external member body differs')
   wr(readbacks/f'{part}.json',{'id':id,'name':name,'scope':scope,'part':part,'group':g,'run_id':int(e['GITHUB_RUN_ID']),'actual_head':e['GITHUB_SHA'],'wrapper_sha256':sha,'verified_bytes':True})
   z0.unlink();print('Actual externally durable group',g,part,id);return
  except (subprocess.SubprocessError,ValueError,KeyError,OSError,zipfile.BadZipFile):time.sleep(8)
 raise RuntimeError('Group artifact not externally visible/verified; stop before next expensive block or assembly, preserve prior durable blocks')
def main():
 mode,*a=sys.argv[1:]
 if mode=='initial':initial(Path(a[0]).resolve(),Path(a[1]).resolve())
 elif mode=='raw':raw(Path(a[0]).resolve(),Path(a[1]).resolve(),int(a[2]))
 elif mode=='emergency':emergency(Path(a[0]).resolve(),Path(a[1]).resolve())
 elif mode=='seal':export_seal(Path(a[0]).resolve(),Path(a[1]).resolve())
 elif mode=='readback':readback(Path(a[0]).resolve(),a[1],int(a[2]))
 elif mode=='scope':
  _,_,g,v=env()
  i=int(a[0]);f,l=v['blocks'][i-1] if i else v['range'];print(f"{f}:{l}")
 else:raise SystemExit(2)
if __name__=='__main__':main()
