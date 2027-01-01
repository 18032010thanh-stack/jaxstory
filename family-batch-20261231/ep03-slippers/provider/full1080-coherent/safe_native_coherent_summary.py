"""Allowlisted actual scope+same-run full source numeric; no raw .blend/images or fake approval."""
import gzip,hashlib,json,os,sys
from pathlib import Path
import provider_r29_coherent_gate as gate
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import manifest_preflight
p,out,common=map(Path,sys.argv[1:]);out.mkdir(exist_ok=False)
def rd(n):return json.loads((p/n).read_text())
def H(n):return hashlib.sha256((p/n).read_bytes()).hexdigest()
s=rd('spec.json');N=rd('native.json');F=rd('full-native.json');X=rd('actual-scoped-native-equivalence.json');B=rd('r29-full1080-same-run-style-source-equivalence.json');S=rd('shared-contract-provenance.json')
assert X['actual_scope_snapshot_sha256']==H('native.json') and X['actual_whole_snapshot_sha256']==H('full-native.json')
assert X['actual_all_scoped_frames_diagnostics_art_rays_exact_whole'] and X['actual_all54_same_run_fresh_neutral_shared_historical_exact']
assert H('native.blend')==N['native_sha256']==F['native_sha256']==B['actual_current_full1080_native_sha256']
assert B['actual_current_snapshot_sha256']==H('full-native.json') and B['actual_same_run_all164_object_rig_camera_material_slot_states_exact'] and B['actual_all35_art_style_signatures_exact_prior'] and B['actual_all57_canonical_material_signatures_exact_prior'] and B['actual14_source_semantics_exact_prior']
actual=gate.provider(gate.env());binding=gate.gate_expected(gate.env(),p,actual,N)
manifest=manifest_preflight.check(p,gate.REQUIRED,p/'fresh-neutral-donor.json')
(out/'manifest-pre-review.json').write_text(json.dumps(manifest,indent=2)+'\n')
for n,fn in [('native.json','native-scoped-numeric.json.gz'),('full-native.json','native-full164-numeric.json.gz')]:
 with gzip.open(out/fn,'wb') as z:z.write((p/n).read_bytes())
files=['collector-receipt.json','scope-visibility.json','active-s01-entire.json','active-all-story-physics.json','physical-material-gate.json','roll-support.json','custody-semantic.json','wrap-semantic.json','live-face.json','neutral-live-face.json','true-ground-support.json','actual-visual-rays.json','official-pair-visibility.json','shade-light-loaded.json','shade-light-source.json','complete-source-causal-supplement.json','calendar-motion-loaded.json','calendar-motion-author.json','calendar-frozen-delta.json','phone-native-resolution-proof.json','preview-native-equivalence.json','accepted-r27-basis.json','accepted-r29-style-basis.json','r29-palette-author.json','r29-palette-loaded.json','r29-palette-phone-loaded.json','r29-full1080-same-run-style-source-equivalence.json','full-source-preflight-spec.json','full-source-cinematic-strict.json','full-cinematic-pre-advertise.json','s01-source-cinematic-strict.json','cinematic-pre-advertise.json','shared-contract-provenance.json','fresh-neutral-donor.json','actual-scoped-native-equivalence.json']
if (p/'actual-current-global-source-anchors.json').is_file():files.append('actual-current-global-source-anchors.json')
for n in files:(out/n).write_bytes((p/n).read_bytes())
# Shared donor evidence is historical exact canonical numeric reference only,
# not used to skip fresh actual neutral actor signature check.
assert hashlib.sha256((common/'donor.json').read_bytes()).hexdigest()==S['shared_files']['donor.json']
(out/'shared-historical-donor.json').write_bytes((common/'donor.json').read_bytes())
receipt=rd('collector-receipt.json')
assert receipt['actual_target_native_sha256']==F['native_sha256'] and receipt['actual_target_snapshot_sha256']==H('full-native.json')
assert receipt['workflow_head']==os.environ['GITHUB_SHA'] and receipt['provider_run_id']==int(os.environ['GITHUB_RUN_ID'])
assert receipt['actual_selected_code_sha256']==hashlib.sha256(Path('production-v1-system/style_collect.py').read_bytes()).hexdigest()
broad=rd('active-all-story-physics.json');material=rd('physical-material-gate.json');vis=rd('official-pair-visibility.json')
assert broad['native_sha256']==F['native_sha256'] and vis['official_snapshot_sha256']==H('full-native.json')
assert not material['unexpected_material_pairs']
(a,b)=N['frame_range'];pairs={}
for n in range(a,b+1):
 for x,y,c in N['diagnostics'][str(n)]['intersection_candidates']:pairs.setdefault((x,y),[]).append([n,c])
q={'stage':'V1.1','episode':'ep03-slippers','scene':s['scene'],'scope_key':s['scope_key'],'provider_env':{k:os.environ[k]for k in ('GITHUB_RUN_ID','GITHUB_RUN_ATTEMPT','GITHUB_SHA','GITHUB_JOB','RUNNER_NAME')},
 'job_id':actual['job']['id'],'approval_binding':binding,'native_sha256':N['native_sha256'],'native_evidence_sha256':H('native.json'),'actual_same_runner_full164_snapshot_sha256':H('full-native.json'),
 'protected_actor_identities':N['actor_identities'],'evaluated_scope_frames':len(N['frames']),'actual_scope_collision_pairs':[{'actor':a1,'art':b1,'frames':r}for (a1,b1),r in sorted(pairs.items())],
 'actual_whole_source_physical_pair_types':len(broad['pairs']),'actual_whole_source_official_pair_events':vis['official_candidate_events'],'actual_whole_source_material_review':material['pairs_for_independent_review'],
 'actual_current_scope_cinematic':rd('cinematic-pre-advertise.json'),'actual_scope_native_equivalence':X,'actual_same_run_whole_full1080_style_source_equivalence':B,
 'actual_shared_immutable_contract_sha256':S['shared_files']['contract.json'],'actual_shared_historical_donor_snapshot_sha256':S['shared_files']['donor.json'],'actual_fresh_independent_neutral_snapshot_sha256':H('fresh-neutral-donor.json'),
 'actual_pre_review_manifest_check':{'status':manifest['status'],'immutable_input_name_count':manifest['immutable_input_name_count'],'present_count':len(manifest['present_immutable_input_sha256']),'pending_count':len(manifest['pending_independent_review_names'])},
 'actual_source_proof_sha256':{n:H(n)for n in files},'approval_status':'PENDING_A5_AND_ROOT','render_state':'NOT_STARTED','no_cross_job_raw_aggregation_or_style_stage_claim':True}
(out/'provider-native-proof.json').write_text(json.dumps(q,indent=2)+'\n')
print('Actual scoped + same current full-source numeric allowlist; fresh independent current scope gate pending.',flush=True)
