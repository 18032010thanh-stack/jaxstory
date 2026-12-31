"""Read unattended public-run *checksums* from our private encrypted archive; never decrypt or upload images."""
import os,subprocess as sp,tempfile,pathlib,hashlib,zipfile,json,re,sys
repo=os.environ['GITHUB_REPOSITORY']
runs={52865323561:'base',52866311619:'V2',52868199569:'V1'}
expected={52865323561:'cd3f515d3db1a9bc0ce7f6f1d6496593b604337f',52866311619:'4b5097c027e8b7916d5e8849116dc80d5f0db5ef',52868199569:'3968ff94295d08bb337a508aa514b5d5629f62c3'}
spans={(0,190),(191,447),(448,761),(762,990),(991,1273),(1274,1392)}
dst=pathlib.Path(os.environ.get('HASH_OUT','/tmp/wife-ledger'));dst.mkdir(exist_ok=True)
samples={};receipt={}
for run,kind in runs.items():
 desc=json.loads(sp.check_output(['gh','api',f'repos/{repo}/actions/runs/{run}']))
 assert desc['head_sha']==expected[run] and desc['head_branch']=='episode/wife-v1-v2-20261231',desc['head_sha']
 rows=json.loads(sp.check_output(['gh','api',f'repos/{repo}/actions/runs/{run}/artifacts?per_page=100']))['artifacts'];seen=set()
 for x in rows:
  m=re.fullmatch(r'wife-(V[12])-(\d+)-(\d+)-audit',x['name'])
  if not m or x['expired']:continue
  v,a,b=m.group(1),int(m.group(2)),int(m.group(3))
  if kind=='base':assert (a,b) in spans
  else:assert kind==v and (a,b)==(1127,1183)
  assert (v,a,b) not in seen;seen.add((v,a,b))
  with tempfile.NamedTemporaryFile(suffix='.zip') as f:
   sp.run(['gh','api',f"repos/{repo}/actions/artifacts/{x['id']}/zip"],stdout=f,check=True);f.flush()
   assert f.tell()==x['size_in_bytes']
   h=hashlib.sha256();f.seek(0)
   while buf:=f.read(1<<20):h.update(buf)
   assert x.get('digest','sha256:'+h.hexdigest())=='sha256:'+h.hexdigest();f.seek(0)
   with zipfile.ZipFile(f) as z:
    assert {'audit.cms','png-hashes.txt','continuation.txt','mp4-hashes.txt'}==set(z.namelist())
    # Ciphertext is never opened or decrypted. Archive is discarded before the next range.
    raw=z.read('png-hashes.txt').decode();duration=z.read('continuation.txt').decode().split()
    mp4_hashes={pathlib.PurePosixPath(n).stem:dhash for dhash,n in [line.split() for line in z.read('mp4-hashes.txt').decode().splitlines()]}
  dp={}
  for row in raw.splitlines():
   sha,filename=row.split();mm=re.fullmatch(r'(\d+)\.png',pathlib.PurePosixPath(filename).name);assert mm and re.fullmatch(r'[0-9a-f]{64}',sha);i=int(mm.group(1))-1;assert i not in dp;dp[i]=sha
  assert sorted(dp)==list(range(a,b+1)); assert duration[:3]==[v,f'{a}-{b}',str(b-a+1)]
  inner='-'.join([str(run),v,str(a),str(b)]);samples[inner]=dp;receipt[inner]={'run':run,'commit':expected[run],'kind':kind,'edition':v,'ordinal':[a,b],'count':len(dp),'raw_hash_manifest_sha256':hashlib.sha256(raw.encode()).hexdigest(),'render_seconds':int(duration[3]),'audit_artifact_id':x['id'],'ciphertext_archive_bytes':x['size_in_bytes'],'ciphertext_archive_sha256':h.hexdigest(),'lossless_audit_and_review_hashes':mp4_hashes}
 if kind=='base':assert len(seen)==12
 else:assert len(seen)==1
final={}
for v in ('V1','V2'):
 pics={}
 for k,j in receipt.items():
  if j['edition']==v and j['kind']=='base':pics.update(samples[k])
 assert len(pics)==1393 and sorted(pics)==list(range(1393))
 for k,j in receipt.items():
  if j['edition']==v and j['kind']==v:pics.update(samples[k])
 final[v]=[pics[i] for i in range(1393)];(dst/f'{v}-final-png-sha256.txt').write_text(''.join(f'{i:04d} {p}\n' for i,p in enumerate(final[v])))
(dst/'original-worker-ranges.json').write_text(json.dumps(samples,sort_keys=True));(dst/'range-receipts.json').write_text(json.dumps(receipt,indent=2))
timelines={}
for rid in [52863748543,52864267515,52865323561,52866311619,52868199569]:
 run=json.loads(sp.check_output(['gh','api',f'repos/{repo}/actions/runs/{rid}']))
 jobs=json.loads(sp.check_output(['gh','api',f'repos/{repo}/actions/runs/{rid}/jobs?per_page=100']))['jobs']
 timelines[str(rid)]={'head_sha':run['head_sha'],'run_started_at':run['run_started_at'],'updated_at':run['updated_at'],'status':run['status'],'conclusion':run['conclusion'],'jobs':[{n:j.get(n) for n in ['id','name','status','conclusion','started_at','completed_at','labels']}|{'steps':[{n:a.get(n) for n in ['name','conclusion','started_at','completed_at']} for a in j.get('steps',[])]} for j in jobs]}
(dst/'github-job-timeline.json').write_text(json.dumps(timelines,indent=2))
print('Verified',len(receipt),'native renders,',sum(len(c) for c in samples.values()),'frame hashes, 1393 in both final edits.')
