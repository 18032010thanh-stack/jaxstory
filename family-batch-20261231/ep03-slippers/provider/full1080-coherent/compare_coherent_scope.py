"""Actual official per-scope native proof against independently collected entire current original source."""
from pathlib import Path
import hashlib,json,sys
p,common,system=map(Path,sys.argv[1:]);s=json.loads((p/'spec.json').read_text());scene=s['scene'];a,b=s['output_ordinals']
def rd(n):return json.loads((p/n).read_text())
def H(n):return hashlib.sha256((p/n).read_bytes()).hexdigest()
F=rd('full-native.json');N=rd('native.json');B=rd('r29-full1080-same-run-style-source-equivalence.json');shared=rd('shared-contract-provenance.json');fresh=rd('fresh-neutral-donor.json');historical=json.loads((common/'donor.json').read_text())
assert [a,b]==shared['scopes'][s['scope_key']]['range'] and scene==shared['scopes'][s['scope_key']]['scene']
assert F['frame_range']==[0,163] and N['frame_range']==[a,b] and N['blender_first_frame']==a
assert F['native_sha256']==N['native_sha256']==B['actual_current_full1080_native_sha256']==H('native.blend')
assert B['actual_current_snapshot_sha256']==H('full-native.json') and B['actual_all35_art_style_signatures_exact_prior'] and B['actual_all57_canonical_material_signatures_exact_prior'] and B['actual14_source_semantics_exact_prior'] and B['actual_native_full1080_not_scaled_old_pixels']
assert N['actor_identities']==F['actor_identities']==fresh['actor_identities']==historical['actor_identities']
assert N['inventory_sha256']==F['inventory_sha256']==H('inventory.json')
for k in ('camera_render_mapping','cameras','roles','actor_identities','prop_anchors','resolution','fps','engine','limits','method'):
 assert N[k]==F[k],('Current native scope field differs from actual whole source',k)
for kind in ('frames','diagnostics','cinematic'):
 assert N[kind]=={str(i):F[kind][str(i)]for i in range(a,b+1)},('Scope official collection differs from actual whole source',kind)
assert N['resolution']==[1080,1920] and N['fps']=='30/1'
sys.path.insert(0,str(system.resolve()));import cinematic_guard as guard
assert Path(guard.__file__).resolve()==system.resolve()/'cinematic_guard.py'
plan=rd('s01-source-cinematic-strict.json');clock=rd('source-clock.json');assert H('source-clock.json')==shared['source_clock_sha256']
assert all(q['source_evidence']['path']=='camera-source-intents.json' and q['source_evidence']['sha256']==shared['shared_files']['camera-source-intents.json']for q in plan['segments'])
r=guard.assess(common,s,clock,plan,N,s['dependencies'])
full_c=rd('full-cinematic-pre-advertise.json');expect=[x for x in full_c['official_report']['segments']if a<=x['range'][0]<=x['range'][1]<=b]
assert [(x['range'],x['actual_distinct_art_hits'],x['mid_camera'])for x in r['segments']]==[(x['range'],x['actual_distinct_art_hits'],x['mid_camera'])for x in expect]
assert [x['minimum_distinct_art_hits']for x in plan['segments']]=={'setup':[2,1,1],'porch':[2],'rule':[1,1]}[s['scope_key']]
out={'status':'PASS actual unmodified official source-relative camera guard on scoped stock scene; independent stage review still required','actual_native_sha256':N['native_sha256'],'actual_snapshot_sha256':H('native.json'),'strict_source_plan_sha256':H('s01-source-cinematic-strict.json'),'source_camera_evidence_sha256':shared['shared_files']['camera-source-intents.json'],'official_guard_sha256':hashlib.sha256(Path(guard.__file__).read_bytes()).hexdigest(),'unchanged_source_minima':[x['minimum_distinct_art_hits']for x in plan['segments']],'official_report':r,'whole_actual_strict_cinematic_sha256':H('full-cinematic-pre-advertise.json')}
(p/'cinematic-pre-advertise.json').write_text(json.dumps(out,indent=2)+'\n')
eq={'status':'actual independent stock scoped Blender collection exact rows of same-run full164 authored native; no pixel/shard carry or stage approval',
 'scene':scene,'scope':[a,b],'actual_scope_snapshot_sha256':H('native.json'),'actual_whole_snapshot_sha256':H('full-native.json'),'actual_shared_native_sha256':N['native_sha256'],
 'actual_all_scoped_frames_diagnostics_art_rays_exact_whole':True,'actual_1080_native_and_source_clock_exact_current':True,'actual_scope_blender_first_frame':a,
 'actual_all54_same_run_fresh_neutral_shared_historical_exact':True,'fresh_neutral_snapshot_sha256':H('fresh-neutral-donor.json'),'shared_historical_donor_snapshot_sha256':shared['shared_files']['donor.json'],
 'common_contract_sha256':shared['shared_files']['contract.json'],'actual_full164_same_source_style_equivalence_sha256':H('r29-full1080-same-run-style-source-equivalence.json'),'actual_scope_cinematic_sha256':H('cinematic-pre-advertise.json'),
 'current_scope_not_same_global_job_or_raw_cross_runner_byte_claim':True}
(p/'actual-scoped-native-equivalence.json').write_text(json.dumps(eq,indent=2)+'\n');print('Real stock scope native exactly equals same current whole164 source evidence; current strict guard passes; no pixels',flush=True)
