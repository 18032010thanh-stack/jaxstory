"""Copy only validated numeric/provider preflight, never the scratch content."""
import collections,gzip,hashlib,json,os,sys
import provider_gate
from pathlib import Path
p,out,donor_path=map(Path,sys.argv[1:]);out.mkdir(exist_ok=True)
assert os.getenv('GITHUB_ACTIONS')=='true' and os.getenv('GITHUB_REPOSITORY')=='18032010thanh-stack/jaxstory'
n=(p/'native.json').read_bytes();d=json.loads(n)
assert d['method']=='actual-loaded-blender-style-v1' and d['frame_range']==[0,163]
assert d['native_sha256']==hashlib.sha256((p/'native.blend').read_bytes()).hexdigest()
prov=provider_gate.provider(provider_gate.env());evidence=provider_gate.gate_expected(provider_gate.env(),p,prov,d)
hits=collections.defaultdict(list)
for f,row in d['diagnostics'].items():
 for a,b,q in row['intersection_candidates']:hits[(a,b)].append([int(f),q])
summary={'stage':'V1.1','episode':'ep03-slippers','scene':'s01','evidence_scope':d['frame_range'],
 'provider_env':{k:os.environ[k] for k in ('GITHUB_RUN_ID','GITHUB_RUN_ATTEMPT','GITHUB_SHA','GITHUB_JOB','RUNNER_NAME')},
 'job_id':prov['job']['id'],'approval_binding':evidence,
 'native_sha256':d['native_sha256'],'native_evidence_sha256':hashlib.sha256(n).hexdigest(),
 'protected_actor_identities':d['actor_identities'],'evaluated_frames':len(d['frames']),
 'camera_solid_or_near_flags':[int(i) for i,x in d['cinematic'].items() if x['camera_inside_closed_solid'] or x['near_clip_geometry']],
 'intersection_candidates':[{'actor':a,'art':b,'ordinals_count':len(r),'first':r[0],'last':r[-1]} for (a,b),r in sorted(hits.items())],
 'scope_objects_and_cameras':(json.loads((p/'scope.json').read_text())['after'] if (p/'scope.json').exists() else None),
 'approval_status':'PENDING_A5_AND_ROOT','render_state':'NOT_STARTED'}
with gzip.open(out/'native-numeric.json.gz','wb') as z:z.write(n)
receipt=json.loads((p/'collector-receipt.json').read_text())
assert receipt['actual_target_native_sha256']==d['native_sha256'] and receipt['actual_target_snapshot_sha256']==summary['native_evidence_sha256']
assert receipt['provider_run_id']==int(os.environ['GITHUB_RUN_ID']) and receipt['provider_run_attempt']==int(os.environ['GITHUB_RUN_ATTEMPT']) and receipt['workflow_head']==os.environ['GITHUB_SHA']
assert receipt['actual_selected_code_sha256'] in ('d266afa893705931f38fb8b206e8b9c06ab86f7ce54d9b1f82f24c0337d5ce4a','93d240097da05f27f310f1b948bb25a47719b2d36bb1a8697d0186449a3f0dd1')
select={'byte_verified_exact_cache':'d266afa893705931f38fb8b206e8b9c06ab86f7ce54d9b1f82f24c0337d5ce4a','stock_reference_fallback':'93d240097da05f27f310f1b948bb25a47719b2d36bb1a8697d0186449a3f0dd1'}
assert select[receipt['selected_collector']]==receipt['actual_selected_code_sha256']==hashlib.sha256(Path('production-v1-system/style_collect.py').read_bytes()).hexdigest()
summary['actual_collector_selection']=receipt['selected_collector']
summary['actual_collector_sha256']=receipt['actual_selected_code_sha256']
(out/'collector-receipt.json').write_bytes((p/'collector-receipt.json').read_bytes())
(out/'provider-native-proof.json').write_text(json.dumps(summary,indent=2)+'\n')

active=json.loads((p/'active-s01-entire.json').read_text())
assert active['frames']==list(range(164)) and not active['candidate_intersections']
(out/'active-s01-entire.json').write_text(json.dumps(active,indent=2)+'\n')

wrap=json.loads((p/'wrap-semantic.json').read_text())
assert wrap['ordinals']==list(range(37,62)) and not wrap['issues']
(out/'wrap-semantic.json').write_text(json.dumps(wrap,indent=2)+'\n')
actual_donor=donor_path.read_bytes(); neutral=json.loads(actual_donor)
assert receipt['actual_neutral_snapshot_sha256']==hashlib.sha256(actual_donor).hexdigest() and receipt['actual_neutral_native_sha256']==neutral['native_sha256']
assert neutral['method']=='actual-loaded-blender-style-v1' and neutral['frame_range']==[0,0]
diffs=[(role,key) for role,dig in d['actor_identities'].items() for key,h in dig.items() if neutral['actor_identities'].get(role,{}).get(key)!=h]
assert set(neutral['actor_identities'])==set(d['actor_identities'])
(out/'donor.json').write_bytes(actual_donor)
(out/'neutral-donor-summary.json').write_text(json.dumps({'native_donor_sha':neutral['native_sha256'],'snapshot_sha256':hashlib.sha256(actual_donor).hexdigest(),'neutral_identity_mismatches':diffs,'status':'numeric identity check, independent QA pending'},indent=2)+'\n')
