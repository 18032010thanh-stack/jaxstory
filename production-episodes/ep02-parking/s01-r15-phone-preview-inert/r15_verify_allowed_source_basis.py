'''A2 legitimate old content check. Authorizes numeric rehydration only, never render or old scene approval.'''
from pathlib import Path
import hashlib,json,sys
job,out=map(Path,sys.argv[1:]); snapshot=job/'native.json'; native=job/'Parking_v11.blend'; cam=job/'r14-motion-basis.json'
state=json.loads(snapshot.read_text()); stable=json.loads(cam.read_text()); spec=json.loads((job/'spec.json').read_text()); clk=json.loads((job/'source-clock.json').read_text())
sha=lambda f:hashlib.file_digest(f.open('rb'),'sha256').hexdigest()
enc=lambda o:hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':'),allow_nan=False,ensure_ascii=False).encode()).hexdigest()
assert spec['production_trial_kind']=='whole_s01_v11_motion' and [spec[k]for k in ('episode','scene','output_ordinals')]==['ep02-parking','s01',[0,146]]
ref=clk['source_sha256']; assert ref=='4dfc9cb5da47a6c7f92a0f93cca27656bcc2e17a1633163c1e08c6e2124db555' and clk['output_to_source_ordinal'][:147]==list(range(0,293,2))
sections={k:enc(v)for k,v in state.items()if k not in {'native_sha256','inventory_sha256'}}
assert sections==stable['exact_evaluated_state_sections'] and state['native_sha256']==sha(native)
assert not out.exists();out.write_text(json.dumps({'schema':1,'scope':'pre-existing exact positional/source binding authorized for R15 numerical authoring only','actual_source_sha256':ref,'actual_supported_positional_source_snapshot_sha256':sha(snapshot),'held_old_scene_review_does_not_authorize_render':True,'verified_reopened_native_sha256':state['native_sha256'],'scope_30fps':[0,146],'locked_canonical_baseline_digests':sections},indent=2)+'\n');print('Full six protected old positional/actor source proof sections match authentic previous provider; R15 authoring ONLY.')
