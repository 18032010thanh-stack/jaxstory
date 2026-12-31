"""Independent root readback/helper; no GitHub writes or Blender visual render."""
import hashlib,json,re,sys,zipfile
from pathlib import Path
S=Path.cwd()/'production-v1-system'
sys.path.insert(0,str(S));import v1
out=Path(sys.argv[1]).resolve();cfg=json.loads(Path(sys.argv[2]).read_text())
out.mkdir(mode=0o700)
run=int(cfg['actual_run_id']);attempt=int(cfg['actual_attempt']);head=cfg['actual_head_sha']
assert cfg['fixture_scope_only'] is True and re.fullmatch(r'[0-9a-f]{40}',head)
jobs=json.loads(Path(cfg['independent_jobs_api_json']).read_text())['jobs']
ext=out/'evidence';ext.mkdir()
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def obj(p):return json.loads(p.read_text())
def ref(p):return {'path':p.name,'sha256':sha(p)}
def write(p,d):p.write_text(json.dumps(d,indent=2)+'\n')
def unpack(a,d,good):
 p=Path(a['actual_gitHub_zip']);assert sha(p)==a['archive_sha256'].removeprefix('sha256:')
 d.mkdir()
 with zipfile.ZipFile(p)as z:
  assert len(z.namelist())==len(set(z.namelist()))
  for n in z.namelist():
   assert good(n) and 0<z.getinfo(n).file_size<25_000_000
   q=d/n;q.parent.mkdir(exist_ok=True,parents=True);q.write_bytes(z.read(n))
def rootallow(n):
 return n in {'plan.json','transport-basis.json','store/snapshots/frozen-public-fixture.json'} or bool(re.fullmatch(r'store/objects/[0-9a-f]{64}',n))
rootpub=out/'public-primitives-root'
unpack(cfg['artifacts']['synthetic_checkpoint'],rootpub,rootallow)
basis=obj(rootpub/'transport-basis.json'); plan=rootpub/'plan.json'
assert basis['run_id']==run and basis['run_attempt']==attempt and basis['workflow_sha']==head and basis['plan_sha256']==sha(plan)
order={'publisher':'shard-01','receiver':'shard-02'}
rawrows={};dirs=[];prs={};shared=[]
for role,shard in order.items():
 a=cfg['artifacts'][role]
 same=[q for q in jobs if q['id']==a['completed_actual_job_id'] and q['name']==role and q['run_id']==run and q['status']=='completed' and q['conclusion']=='success']
 assert len(same)==1
 j=same[0]
 # User-facing GitHub connector jobs list may omit some raw REST properties.
 # Read exact raw evidence independently whenever available; use receipt only
 # for equality, never to invent actual success or matching runner identity.
 assert j['head_sha']==head and j['runner_name']
 pack=out/f'safe-raw-{role}'
 prefix={'plan.json','actual-job-proof.json','real-own-active-provider.json','actual-transport-readback.json','actual-safe-frame-worker.json','runner-binding.json','runner-receipt.json'}
 def raw_allow(n):return n in prefix or bool(re.fullmatch(r'chunks/[0-9]{8}-[0-9]{8}-[0-9a-f]{12}/(?:render_[0-9]{8}\.png|receipt\.json)',n))
 unpack(a,pack,raw_allow)
 assert sha(pack/'plan.json')==sha(plan)
 b=obj(pack/'runner-binding.json');r=obj(pack/'runner-receipt.json')
 c=b['run'];assert (c['run_id'],c['run_attempt'],c['workflow_commit'],c['job_id'],c['runner_name'])==(run,attempt,head,j['id'],j['runner_name'])
 assert c['job_key']==role and r['binding']==b and b['shard']==shard and b['fixture_test_only']
 assert len(r['frames'])==(8 if role=='publisher' else 9)
 rawrows[shard]=r
 w=out/f'worker-{role}'
 v1.restore(rootpub/'store','frozen-public-fixture',w,basis['manifest_sha256'])
 assert sha(w/'job.json')==basis['job_sha256'] and sha(w/'fixture.blend')==basis['native_sha256']
 for f in (p for p in pack.rglob('*')if p.is_file()):
  n=f.relative_to(pack).as_posix()
  if n.startswith('chunks/') or n in ('runner-binding.json','runner-receipt.json'):v1.copy_verified(f,w/n,sha(f))
 dirs.append(w)
 q=ext/f'actual-completed-{role}.json';write(q,j)
 ar=ext/f'actual-zip-readback-{role}.json';write(ar,{'path':Path(a['actual_gitHub_zip']).name,'archive_sha256':a['archive_sha256'],
    'actual_artifact_id':int(a['actual_artifact_id']),'proof_from_independent_provider_readback':True})
 prs[shard]={'provider':'github_actions','status':'completed','conclusion':'success','run':c,'receipt_sha256':sha(pack/'runner-receipt.json'),
  'provider_readback_evidence':ref(q),'artifact_readback_evidence':ref(ar)}
 shared.append((j['runner_name'],r['frames']['0']['rgb_sha256']))
assert shared[0][0]!=shared[1][0] and shared[0][1]==shared[1][1]
agg=out/'aggregate'
v1.restore(rootpub/'store','frozen-public-fixture',agg,basis['manifest_sha256'])
results=ext/'provider-results.json'
write(results,{'schema':1,'fixture_test_only':True,'plan_sha256':sha(plan),'root_id':obj(plan)['capacity']['root_id'],'jobs':prs})
done=v1.runner_aggregate(agg,plan,results,dirs)
assert done['aggregated']==16 and done['missing']==[] and done['independent_shards']==2 and done['fixture_test_only']
write(out/'independent-fixture-completion.json',{'actual_run_id':run,'both_worker_raw_artifacts_immutable':True,'transport_same_exact_job_sha':basis['job_sha256'],
  'unchanged_source_native_sha256':basis['native_sha256'],'decoded_common_RGB':shared[0][1],'independent_official_aggregate':done,
  'production_changes_or_clearance':False})
print(json.dumps(done))
