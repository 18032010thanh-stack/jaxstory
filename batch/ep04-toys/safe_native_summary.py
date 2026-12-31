"""Copy only validated numeric/provider preflight, never the scratch content."""
import collections,gzip,hashlib,json,os,sys
import provider_gate
from pathlib import Path
p,out=map(Path,sys.argv[1:]);out.mkdir(exist_ok=True)
assert os.getenv('GITHUB_ACTIONS')=='true' and os.getenv('GITHUB_REPOSITORY')=='18032010thanh-stack/jaxstory'
n=(p/'native-evidence.json').read_bytes();d=json.loads(n)
assert d['method']=='actual-loaded-blender-style-v1' and d['frame_range']==[0,219]
assert d['native_sha256']==hashlib.sha256((p/'native.blend').read_bytes()).hexdigest()
neutral=(p/'donor.json').read_bytes();nd=json.loads(neutral)
assert nd['method']=='actual-loaded-blender-style-v1' and nd['frame_range']==[0,0]
assert nd['native_sha256']==hashlib.sha256((p/'donor.native.blend').read_bytes()).hexdigest()
visibility=(p/'provider-candidate-visibility.json').read_bytes();vd=json.loads(visibility)
assert vd['native_sha256']==d['native_sha256'] and vd['native_evidence_sha256']==hashlib.sha256(n).hexdigest()
diff={k:[x for x,v in d['actor_identities'][k].items() if nd['actor_identities'][k][x]!=v] for k in d['actor_identities']}
motion=(p/'opening-motion-numeric.json').read_bytes();md=json.loads(motion)
whole_raw=(p/'opening-whole-motion-numeric.json').read_bytes();whole=json.loads(whole_raw)
assert whole['native_sha256']==d['native_sha256'] and not whole['source_motion_hard_failures']
assert set(whole['all_output_base0_through219_and_220_boundary'])=={str(i) for i in range(1,222)} and d['resolution']==[432,768]
prone_raw=(p/'opening-prone-route-active-proof.json').read_bytes();pp=json.loads(prone_raw)
assert pp['actual_native_sha256']==d['native_sha256'] and pp['direct_actual_visible_physical_test_scope']==[171,219] and len(pp['rows'])==49 and not pp['failures']
gait_raw=(p/'opening-threshold-actual-gait.json').read_bytes();gp=json.loads(gait_raw)
assert gp['native_sha256']==d['native_sha256'] and gp['scope_exact_output_ordinals']==[0,43] and len(gp['frames'])==44 and not gp['hard_failures']
assert md['native_sha256']==d['native_sha256'] and md['official_output_ordinals']==[0,219]
assert md['active_prop_pairs']['frames']==220 and md['architecture']['frames']==220
look=(p/'opening-visual-logic.json').read_bytes();ld=json.loads(look)
assert ld['native_sha256']==d['native_sha256'] and not ld['material_visual_logic_flags'] and len(ld['frame_rows'])==69 and set(map(str,range(172,221)))<=set(ld['frame_rows'])
focal=(p/'opening-r24-focal-proof.json').read_bytes();fd=json.loads(focal)
assert fd['native_sha256']==d['native_sha256'] and not fd['hard_failures']
physical_focal=(p/'opening-r24-physical-focal.json').read_bytes();pd=json.loads(physical_focal)
assert pd['native_sha256']==d['native_sha256'] and not pd['physical_flags']
liveface=(p/'live-face-witness.json').read_bytes();lf=json.loads(liveface)
neutralface=(p/'neutral-face-witness.json').read_bytes();nf=json.loads(neutralface)
assert lf['mode']=='opening' and lf['total_verified_native_frames']==220 and lf['native_sha256']==d['native_sha256']
assert nf['mode']=='neutral' and nf['total_verified_native_frames']==1 and nf['native_sha256']==nd['native_sha256']
assert lf['plan_sha256']==nf['plan_sha256']==hashlib.sha256((p/'face-expression-plan.json').read_bytes()).hexdigest()
# Exercise the unchanged official cinematic validation before an approval is sought.
# It prevents spending a QA window on an already known unsignable view/template.
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'production-v1-system'))
import cinematic_guard
spec=json.loads((p/'spec.json').read_text())
cinematic=cinematic_guard.assess(p,spec,json.loads((p/'source-clock.json').read_text()),
    json.loads((p/'cinematic.json').read_text()),d,set(spec['dependencies']))
prov=provider_gate.provider(provider_gate.env());evidence=provider_gate.gate_expected(provider_gate.env(),p,prov,d)
hits=collections.defaultdict(list)
for f,row in d['diagnostics'].items():
 for a,b,q in row['intersection_candidates']:hits[(a,b)].append([int(f),q])
summary={'stage':'V1.1','episode':'EP04','scene':'toys-01-entry','evidence_scope':d['frame_range'],
 'provider_env':{k:os.environ[k] for k in ('GITHUB_RUN_ID','GITHUB_RUN_ATTEMPT','GITHUB_SHA','GITHUB_JOB','RUNNER_NAME')},
 'job_id':prov['job']['id'],'approval_binding':evidence,
 'native_sha256':d['native_sha256'],'native_evidence_sha256':hashlib.sha256(n).hexdigest(),
 'protected_actor_identities':d['actor_identities'],'evaluated_frames':len(d['frames']),
 'camera_solid_or_near_flags':[int(i) for i,x in d['cinematic'].items() if x['camera_inside_closed_solid'] or x['near_clip_geometry']],
 'intersection_candidates':[{'actor':a,'art':b,'ordinals_count':len(r),'first':r[0],'last':r[-1]} for (a,b),r in sorted(hits.items())],
 'actual_cinematic_preflight':cinematic,'scope_cameras_and_paths':{'count_camera_definitions':len(d['cameras']),'dependency_count':len(json.loads((p/'rebased-deps.json').read_text())['dependencies'])},
 'same_scope_actual_visibility':json.loads((p/'visibility-preflight.json').read_text()), 'same_job_neutral_donor':{'method':nd['method'],'native_sha256':nd['native_sha256'],'snapshot_sha256':hashlib.sha256(neutral).hexdigest(),'identity_differences':diff,'actor_identities':nd['actor_identities']},'active_actual_bvh_candidate_pairs':vd['active_pair_count'],'hidden_only_actual_bvh_candidate_pairs':vd['hidden_only_pair_count'],'approval_status':'PENDING_A5_AND_ROOT','render_state':'NOT_STARTED'}
with gzip.open(out/'native-numeric.json.gz','wb') as z:z.write(n)
with gzip.open(out/'independent-neutral-donor-numeric.json.gz','wb') as z:z.write(neutral)
with gzip.open(out/'same-run-candidate-visibility.json.gz','wb') as z:z.write(visibility)
with gzip.open(out/'same-run-opening-motion-numeric.json.gz','wb') as z:z.write(motion)
for name,expected in [('native-evidence.json',n),('donor.json',neutral)]:
 reader=json.loads((p/(name+'.reader.json')).read_text())
 assert reader['actual_full_snapshot_sha256']==hashlib.sha256(expected).hexdigest()
 (out/(name+'.reader.json')).write_text(json.dumps(reader,indent=2)+'\n')
(out/'same-run-opening-visual-logic.json').write_bytes(look)
(out/'same-run-r24-focal-proof.json').write_bytes(focal)
(out/'same-run-whole-action-motion.json.gz').write_bytes(gzip.compress(whole_raw,compresslevel=6,mtime=0))
(out/'same-run-opening-prone-route-active-proof.json.gz').write_bytes(gzip.compress(prone_raw,compresslevel=6,mtime=0))
(out/'same-run-opening-threshold-gait.json.gz').write_bytes(gzip.compress(gait_raw,compresslevel=6,mtime=0))
(out/'same-run-r24-physical-focal.json').write_bytes(physical_focal)
(out/'same-run-live-face-witness.json').write_bytes(liveface)
(out/'same-run-neutral-face-witness.json').write_bytes(neutralface)
(out/'provider-native-proof.json').write_text(json.dumps(summary,indent=2)+'\n')
