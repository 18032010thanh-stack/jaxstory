"""Exact private runner copies of the R26 stock scripts, with new independent two-witness admission.
No renderer invocation. No broad validator or original repository runtime changed.
"""
import argparse, hashlib, json, os, re
from pathlib import Path
PIN={
 'batch/ep04-toys/gh_workflow_steps.sh':'19b1a3fba25df637fc420a80e716d3560865e291c7b287bd65d5249e752a7312',
 'batch/ep04-toys/stage-spec-template.json':'f42d2056dbe269d5154ca59d4eddc33c0bdfe7fbe807d9e2a83957254f13e8d0',
 'batch/ep04-toys/slice_opening.py':'a238509ff0cce36e02c1bbc49489cedb4dbdf6142f2661611d942cdd96876598',
 'batch/ep04-toys/provider_gate.py':'20832c065e9bd47794eb0acd1e2bec87407fbb3b91db94658a2ceb2f1c79e4c5',
 'batch/ep04-toys/safe_native_summary.py':'3f5b52c2459a7392e1824c114cbba2e3420e72ff4266229abcd414bf0e613e5d',
 'batch/ep04-toys/entry_contract.py':'9b2c04fd257a194b9ee273c938aca73ad6779290fde5556fd60a2c7afe15a19b',
 'production-v1-system/v1.py':'684db5545c178356e17bc5ff816e7f5204aca3a7f57744adf71defadd19c0abb'
}
NEW='ep04_bright_cartoon_two_actual_witnesses'
SOURCE='bec65d22c3fa37d9287e748764ccd1527f938602351d0ecd555df628fea14e4b'
EXTRA=('reconstructed-motion-producer.json','bright-cartoon-style-producer.json','recovery-reopened-current-native.json')
def replace(s,a,z):
 assert s.count(a)==1,(a,s.count(a))
 return s.replace(a,z)
def get(root):
 o={}
 for n,h in PIN.items():
  raw=(root/n).read_bytes();assert hashlib.sha256(raw).hexdigest()==h,n
  o[n]=raw.decode('utf-8')
 return o
def adapt(root):
 v=get(root)
 ep='batch/ep04-toys/'
 n=ep+'stage-spec-template.json';s=json.loads(v[n])
 s.update(attempt='v11-r28-bright-cartoon-two-witness-recovery',resolution=[1080,1920],production_trial_kind=NEW,preview_only=True)
 s['dependencies']=sorted(set(s['dependencies'])|set(EXTRA));v[n]=json.dumps(s,indent=2)+'\n'
 n=ep+'slice_opening.py';v[n]=replace(v[n],'S.render.resolution_x=432;S.render.resolution_y=768','S.render.resolution_x=1080;S.render.resolution_y=1920')
 n=ep+'gh_workflow_steps.sh';t=v[n]
 needle='    "$py" "$here/runner_prepare.py" "$NATIVE_DIR" --blender blender --stage "${STAGE:-v11}"'
 added='''    test "${STAGE:-v11}" = v11
    bash "$here/recovery-20270101/assemble_recovery_delta_INERT.sh" "$NATIVE_DIR" "$PROOF/recovery-producer"
    install -D -m 600 "$PROOF/recovery-producer/reconstructed-motion-producer.json" "$JOB/reconstructed-motion-producer.json"
    install -D -m 600 "$PROOF/recovery-producer/bright-cartoon-style-producer.json" "$JOB/bright-cartoon-style-producer.json"'''
 t=replace(t,needle,needle+'\n'+added)
 a='    "$py" "$here/spec_entries.py" "$JOB" bind'
 t=replace(t,a,a+'\n    blender -b "$JOB/native.blend" --disable-autoexec -t 2 --python-exit-code 92 --python "$here/recovery-20270101/r28_current_native_action_guard.py" -- "$JOB" "$here/r24_focal_proof.py"')
 a='    blender -b "$JOB/native.blend" --disable-autoexec -t 2 --python-exit-code 92 --python "$here/r24_physical_focal.py" -- "$JOB/opening-r24-physical-focal.json"'
 t=replace(t,a,a.replace('$here/r24_physical_focal.py','$here/recovery-20270101/r28_source_latched_physical_guard.py'))
 v[n]=t
 n=ep+'provider_gate.py';s=v[n]
 s=replace(s,'WITNESS_SCOPE=tuple(range(AUTHORIZED_MOTION_RANGE[0],AUTHORIZED_MOTION_RANGE[1]+1))','WITNESS_SCOPE=(143,196)')
 s=replace(s,"need(r.get('production_trial_kind')=='ep04_opening_phone_mute_motion_only' and r.get('preview_only') is True and r['resolution']==[432,768],'Native purpose is exact whole opening motion')",f"need(r.get('production_trial_kind')=='{NEW}' and r.get('preview_only') is True and r['resolution']==[1080,1920],'Exact current non-final two-witness review profile')")
 s=replace(s,"'preview_only':True,'preview_resolution':[432,768],","'preview_only':True,'preview_resolution':[1080,1920],\n         'same_run_reconstructed_motion_producer_sha256':sha(job/'reconstructed-motion-producer.json'),\n         'same_run_bright_cartoon_style_producer_sha256':sha(job/'bright-cartoon-style-producer.json'),\n         'same_run_recovery_reopened_current_native_sha256':sha(job/'recovery-reopened-current-native.json'),")
 s=replace(s,"PASS_NATIVE_FOR_WHOLE_OPENING_PHONE_MOTION_PREVIEW","PASS_NATIVE_FOR_EP04_BRIGHT_CARTOON_TWO_WITNESSES")
 s=replace(s,"need(plan['core']==[list(AUTHORIZED_MOTION_RANGE)] and len(plan['shards'])==1,'Root admitted only exact whole EP04 first-scene motion and one worker')","need(plan['core']==[[i,i] for i in WITNESS_SCOPE] and len(plan['shards'])==1,'Root admitted only exact EP04 ordinals143 and196 and one worker')")
 s=replace(s,"print(f'--only\\n{AUTHORIZED_MOTION_RANGE[0]}:{AUTHORIZED_MOTION_RANGE[1]}')","print('\\n'.join(q for i in WITNESS_SCOPE for q in ('--only',f'{i}:{i}')))")
 v[n]=s
 n=ep+'safe_native_summary.py';s=v[n]
 s=replace(s,"and d['resolution']==[432,768]","and d['resolution']==[1080,1920]")
 a='prov=provider_gate.provider(provider_gate.env());evidence=provider_gate.gate_expected(provider_gate.env(),p,prov,d)'
 s=replace(s,a,'''reopened=json.loads((p/'recovery-reopened-current-native.json').read_bytes())
assert reopened['native_sha256']==d['native_sha256'] and reopened['hard_failures']==[] and len(reopened['pledge'])==47 and len(reopened['intercept'])==34
assert json.loads((p/'bright-cartoon-style-producer.json').read_bytes())['protected_before_equals_after'] is True
physical_reconstruction=json.loads((p/'reconstructed-motion-producer.json').read_bytes())
assert len(physical_reconstruction['prone'])==49 and len(physical_reconstruction['child_camera'])==5 and not physical_reconstruction['child_camera'].get('hold_final_source_object_visibility')
'''+a)
 a="(out/'provider-native-proof.json').write_text(json.dumps(summary,indent=2)+'\\n')"
 s=replace(s,a,'''for n in ('reconstructed-motion-producer.json','bright-cartoon-style-producer.json','recovery-reopened-current-native.json'):
 (out/n).write_bytes((p/n).read_bytes())
'''+a);v[n]=s
 n=ep+'entry_contract.py';s=v[n]
 s=replace(s,"anchor={'scene':'toys-01-entry'", """# Fixed C placement from the authored collision-avoidance plan (not measured target transforms).
authored_pledge=read('reconstructed-motion-producer.json')['pledge']
observer_delta=authored_pledge[0]['planned_observer_clearance_xy']
assert len(observer_delta)==2 and -.50<=observer_delta[0]<=.12 and -.23<=observer_delta[1]<=.94
assert len(authored_pledge)==47 and all(x['planned_observer_clearance_xy']==observer_delta for x in authored_pledge)
anchor={'scene':'toys-01-entry'""")
 s=replace(s,"'expected_world_xyz':[-3.51,2.08,2.655]","'expected_world_xyz':[-2.41+observer_delta[0],3.63+observer_delta[1],2.655]")
 s=replace(s,"Older son remains to camera-left reacting to the father’s initial pledge; the tiny distinct sister remains right/lower.","Older son remains at the father’s side to camera-left but moves the explicit authored +1.10/+1.55 world offset for the tighter whole-story pledge; the distinct sister remains lower.")
 v[n]=s
 n='production-v1-system/v1.py';s=v[n]
 a='    a=p.parse_args()\n'
 z='''    must(a.cmd in {"style-collect","init","plan","render","runner-partition","checkpoint"},
         "isolated two-frame witness runtime cannot lock, carry, finalize, compose, aggregate, restore or review stage")
    sp=read(safe(a.job,"spec.json"))
    must(sp.get("production_trial_kind")=="ep04_bright_cartoon_two_actual_witnesses" and sp.get("preview_only") is True and
         sp.get("episode")=="EP04" and sp.get("scene")=="toys-01-entry" and sp.get("resolution")==[1080,1920] and
         sp.get("execution_policy")=="github_actions_only" and not sp.get("synthetic_fixture") and
         ((sp.get("native_blend")=="native.blend" and sp.get("output_ordinals")==[0,219]) or
          (a.cmd=="style-collect" and sp.get("native_blend")=="donor.native.blend" and sp.get("output_ordinals")==[0,0])),
         "wrong isolated EP04 real non-final two-witness profile")
    must(read(safe(a.job,sp["source_clock"]))["source_sha256"]=="bec65d22c3fa37d9287e748764ccd1527f938602351d0ecd555df628fea14e4b",
         "wrong original immutable source")
    if a.cmd=="runner-partition":
        must(a.workers==1 and a.only==["143:143","196:196"],"two exact ordinal witnesses only")
    if a.cmd=="render":
        must(a.shard=="shard-01" and a.runner_plan and a.runner_proof and not a.only and a.limit==0,
             "no direct or alternative rendering in review only runtime")
        plan0=read(a.runner_plan)
        must(plan0["core"]==[[143,143],[196,196]] and len(plan0["shards"])==1,"exact two scoped witness plan required")
'''
 s=replace(s,a,a+z);v[n]=s
 for n,s in v.items():
  if n.endswith('.py'):compile(s,n,'exec')
  elif n.endswith('.json'):json.loads(s)
 return v
def main():
 p=argparse.ArgumentParser();p.add_argument('repository',type=Path);p.add_argument('--test-emit',type=Path)
 a=p.parse_args();root=a.repository.resolve()
 if not a.test_emit:
  for k,z in {'GITHUB_ACTIONS':'true','GITHUB_REPOSITORY':'18032010thanh-stack/jaxstory','GITHUB_JOB':'ep04-native','RUNNER_ENVIRONMENT':'github-hosted'}.items():assert os.environ.get(k)==z,k
  assert os.environ['GITHUB_RUN_ID'].isdigit() and re.fullmatch('[a-f0-9]{40}',os.environ['GITHUB_SHA'])
  assert os.environ.get('GITHUB_REF_NAME')=='jax-family-ep04-cartoon-recovery-20270101'
 final=adapt(root)
 dest=a.test_emit.resolve() if a.test_emit else root
 for n,s in final.items():
  if a.test_emit:(dest/n).parent.mkdir(parents=True,exist_ok=True);assert not (dest/n).exists()
  (dest/n).write_text(s)
 print('Current R28 exact pinned shadow-adapted runner: full actual native checks, two output ordinals only; no render called.')
if __name__=='__main__':main()
