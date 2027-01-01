"""Actual independently collected stock scope rows vs same-run whole actual 1080 source."""
from pathlib import Path
import hashlib,json,sys
p,common,system=map(lambda x:Path(x).resolve(),sys.argv[1:]);s=json.loads((p/'spec.json').read_text());scene=s['scene'];a,b=s['output_ordinals']
def rd(n):return json.loads((p/n).read_text())
def H(n):return hashlib.file_digest((p/n).open('rb'),'sha256').hexdigest()
F=rd('full-native.json');N=rd('native.json');B=rd('full-source-exact-equivalence.json');shared=rd('shared-contract-provenance.json');fresh=rd('fresh-neutral-donor.json');hist=json.loads((common/'donor.json').read_text())
assert shared['scopes'][s['scope_key']]=={'scene':scene,'range':[a,b]}
assert F['frame_range']==[0,146] and N['frame_range']==[a,b] and N['blender_first_frame']==a+1
assert F['native_sha256']==N['native_sha256']==B['actual_native_sha256']==H(s['native_blend'])
assert B['actual_whole_snapshot_sha256']==H('full-native.json') and B['all_147_prior_source_row_fingerprints_equal'] and B['all24_fresh_unchanged_actual'] and B['not_scaled_432_pixels']
assert N['actor_identities']==F['actor_identities']==fresh['actor_identities']==hist['actor_identities'] and N['inventory_sha256']==F['inventory_sha256']==H('inventory.json')
for k in ('camera_render_mapping','cameras','roles','actor_identities','prop_anchors','resolution','fps','engine','limits','method'):assert N[k]==F[k],k
for k in ('frames','diagnostics','cinematic'):assert N[k]=={str(i):F[k][str(i)]for i in range(a,b+1)},k
assert N['resolution']==[1080,1920] and N['fps']=='30/1'
sys.path.insert(0,str(system));import cinematic_guard as guard
plan=rd('cinematic-draft.json');clock=rd('source-clock.json')
R=guard.assess(common,s,clock,plan,N,s['dependencies']);full=rd('full-cinematic-pre-advertise.json')
expect=[x for x in full['official_report']['segments']if a<=x['range'][0]<=x['range'][1]<=b]
assert [(x['range'],x['actual_distinct_art_hits'],x['mid_camera'])for x in R['segments']]==[(x['range'],x['actual_distinct_art_hits'],x['mid_camera'])for x in expect]
assert len(R['segments'])==2
out={'scene':scene,'scope':[a,b],'status':'actual distinct stock source native scope; official current full/scoped exact rows and strict source cinematic verified; no stage/no pixel claim',
 'actual_scope_snapshot_sha256':H('native.json'),'actual_whole_snapshot_sha256':H('full-native.json'),'actual_native_sha256':N['native_sha256'],'actual_all_scope_rows_exact_current_whole':True,
 'actual_resolution':[1080,1920],'actual_scope_blender_first_frame':a+1,'common_contract_sha256':shared['shared_files']['contract.json'],'common_historical_donor_sha256':shared['shared_files']['donor.json'],'fresh_current_neutral_sha256':H('fresh-neutral-donor.json'),'all24_fresh_equal_common_current':True,
 'actual_scope_cinematic_plan_sha256':H('cinematic-draft.json'),'actual_scope_cinematic_report':R,'official_guard_sha256':hashlib.sha256((system/'cinematic_guard.py').read_bytes()).hexdigest(),'previous_whole_current_equivalence_sha256':H('full-source-exact-equivalence.json'),'not_a_cross_worker_shared_native_anchor':True}
dst=p/'actual-scoped-native-equivalence.json';assert not dst.exists();dst.write_text(json.dumps(out,indent=2)+'\n')
