"""Exact R26 stock private runner: real source-material diagnostic with corrected C/E; never whole-scene approval.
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
 'production-v1-system/style_guard.py':'2964e2740d2b20083682199d5ad0d06ff1fbddfd355430a02e732d2a0d51fe9b',
 'production-v1-system/v1.py':'684db5545c178356e17bc5ff816e7f5204aca3a7f57744adf71defadd19c0abb'
}
NEW='ep04_source_material_three_witnesses'
SOURCE='bec65d22c3fa37d9287e748764ccd1527f938602351d0ecd555df628fea14e4b'
EXTRA=('source-style-motion-producer.json','source-style-art-producer.json','source-style-direct-proof.json','source-style-CE-reopened-proof.json','r29-C-pinned-camera-plan.json')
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
 s.update(attempt='r29-source-material-three-witness-no-stage',resolution=[1080,1920],production_trial_kind=NEW,preview_only=True)
 s['dependencies']=sorted(set(s['dependencies'])|set(EXTRA));v[n]=json.dumps(s,indent=2)+'\n'
 n=ep+'slice_opening.py';v[n]=replace(v[n],'S.render.resolution_x=432;S.render.resolution_y=768','S.render.resolution_x=1080;S.render.resolution_y=1920')
 n=ep+'gh_workflow_steps.sh';t=v[n]
 needle='    "$py" "$here/runner_prepare.py" "$NATIVE_DIR" --blender blender --stage "${STAGE:-v11}"'
 added='''    test "${STAGE:-v11}" = v11
    test -f "$NATIVE_DIR/native.blend"
    test ! -e "$NATIVE_DIR/native-before-source-material.blend"
    mv "$NATIVE_DIR/native.blend" "$NATIVE_DIR/native-before-source-material.blend"
    mkdir -m 700 -p "$PROOF/source-style"
    blender -b "$NATIVE_DIR/native-before-source-material.blend" --disable-autoexec -t 2 --python-exit-code 92 --python "$here/r29-source-style-20270101/r29_source_diagnostic_author.py" -- "$NATIVE_DIR/native.blend" "$PROOF/source-style/source-style-motion-producer.json" "$PROOF/source-style/source-style-art-producer.json" "$here/r24_focal_proof.py"
    install -D -m 600 "$PROOF/source-style/source-style-motion-producer.json" "$JOB/source-style-motion-producer.json"
    install -D -m 600 "$PROOF/source-style/source-style-art-producer.json" "$JOB/source-style-art-producer.json"
    install -D -m 600 "$here/r29-source-style-20270101/r29-C-pinned-camera-plan.json" "$JOB/r29-C-pinned-camera-plan.json"'''
 t=replace(t,needle,needle+'\n'+added)
 a='    "$py" "$here/spec_entries.py" "$JOB" bind'
 t=replace(t,a,a+'\n    blender -b "$JOB/native.blend" --disable-autoexec -t 2 --python-exit-code 92 --python "$here/r29-source-style-20270101/r29_source_style_direct_probe.py" -- "$JOB/source-style-direct-proof.json"\n    blender -b "$JOB/native.blend" --disable-autoexec -t 2 --python-exit-code 92 --python "$here/r29-source-style-20270101/r29_CE_reopened_actual_proof.py" -- "$JOB" "$here/r24_focal_proof.py"')
 v[n]=t
 n=ep+'provider_gate.py';s=v[n]
 s=replace(s,'WITNESS_SCOPE=tuple(range(AUTHORIZED_MOTION_RANGE[0],AUTHORIZED_MOTION_RANGE[1]+1))','WITNESS_SCOPE=(16,143,196)')
 s=replace(s,"need(r.get('production_trial_kind')=='ep04_opening_phone_mute_motion_only' and r.get('preview_only') is True and r['resolution']==[432,768],'Native purpose is exact whole opening motion')",f"need(r.get('production_trial_kind')=='{NEW}' and r.get('preview_only') is True and r['resolution']==[1080,1920],'Exact current non-final two-witness review profile')")
 s=replace(s,"'preview_only':True,'preview_resolution':[432,768],","'preview_only':True,'preview_resolution':[1080,1920],\n         'same_run_source_style_motion_sha256':sha(job/'source-style-motion-producer.json'),\n         'same_run_source_style_C_pinned_camera_plan_sha256':sha(job/'r29-C-pinned-camera-plan.json'),\n         'same_run_source_style_art_sha256':sha(job/'source-style-art-producer.json'),\n         'same_run_source_style_direct_proof_sha256':sha(job/'source-style-direct-proof.json'),\n         'same_run_source_style_CE_reopened_sha256':sha(job/'source-style-CE-reopened-proof.json'),\n         'source_style_witness_scope':[16,143,196], 'open_motion_issues':['FAM04-S01-CHILD-CAUSE-READABILITY-015','FAM04-S01-INTERCEPT-GROUND-SUPPORT-016','FAM04-S01-PRONE-GRIN-CONTINUITY-017'],")
 s=replace(s,"PASS_NATIVE_FOR_WHOLE_OPENING_PHONE_MOTION_PREVIEW","PASS_NATIVE_FOR_EP04_SOURCE_MATERIAL_THREE_WITNESSES")
 s=replace(s,"need(plan['core']==[list(AUTHORIZED_MOTION_RANGE)] and len(plan['shards'])==1,'Root admitted only exact whole EP04 first-scene motion and one worker')","need(plan['core']==[[i,i] for i in WITNESS_SCOPE] and len(plan['shards'])==1,'Root admitted only exact EP04 ordinals16,143 and196 and one worker')")
 s=replace(s,"print(f'--only\\n{AUTHORIZED_MOTION_RANGE[0]}:{AUTHORIZED_MOTION_RANGE[1]}')","print('\\n'.join(q for i in WITNESS_SCOPE for q in ('--only',f'{i}:{i}')))")
 a=" phy=read(job/'physical.json')"
 s=replace(s,a,a+"\n need(phy.get('source_style_witness_scope')==[16,143,196] and phy.get('open_motion_issues')==exp['open_motion_issues'] and [x['range'] for x in phy['ranges']]==[[16,16],[143,143],[196,196]],'Only exact independently reviewed still diagnostic; whole motion remains HOLD')")
 v[n]=s
 n=ep+'safe_native_summary.py';s=v[n]
 s=replace(s,"and d['resolution']==[432,768]","and d['resolution']==[1080,1920]")
 a='prov=provider_gate.provider(provider_gate.env());evidence=provider_gate.gate_expected(provider_gate.env(),p,prov,d)'
 s=replace(s,a,'''d3=json.loads((p/'source-style-direct-proof.json').read_bytes())
ce=json.loads((p/'source-style-CE-reopened-proof.json').read_bytes())
a0=json.loads((p/'source-style-art-producer.json').read_bytes())
m=json.loads((p/'source-style-motion-producer.json').read_bytes())
assert d3['native_sha256']==ce['native_sha256']==d['native_sha256'] and d3['scope_output']==[16,143,196] and d3['flags']==[] and ce['flags']==[]
assert len(ce['C'])==47 and len(ce['E'])==46 and a0['protected_native_roles_pose_prop_camera_digest_before']==a0['protected_native_roles_pose_prop_camera_digest_after']
assert len(a0['physical_practical_geometry'])==3 and all(x['source_round_geometry'] for x in a0['physical_practical_geometry'])
assert len(m['C_body'])==len(m['C_actual_camera'])==47 and len(m['E_grounded_standing_and_exact_grip'])==46 and len(m['unresolved_whole_motion_issues'])==3
assert m['C_pinned_authoring_plan_sha256']==hashlib.sha256((p/'r29-C-pinned-camera-plan.json').read_bytes()).hexdigest()
'''+a)
 a="(out/'provider-native-proof.json').write_text(json.dumps(summary,indent=2)+'\\n')"
 s=replace(s,a,'''for n in ('source-style-motion-producer.json','source-style-art-producer.json','source-style-direct-proof.json','source-style-CE-reopened-proof.json','r29-C-pinned-camera-plan.json'):
 (out/n).write_bytes((p/n).read_bytes())
'''+a);v[n]=s
 n='production-v1-system/style_guard.py';s=v[n]
 a='def validate(root,s,clock):'
 z='''_unchanged_stock_physical_checks=physical_checks
def physical_checks(root,p,snapshot,snap_sha):
    # This exact immutable runner shadow is only a color experiment. Preserve
    # actual full evaluated snapshot, cast/cinematic validation and source holds.
    scope=[16,143,196]
    issues=["FAM04-S01-CHILD-CAUSE-READABILITY-015","FAM04-S01-INTERCEPT-GROUND-SUPPORT-016","FAM04-S01-PRONE-GRIN-CONTINUITY-017"]
    spec=jread(path(root,"spec.json"))
    require(spec.get("production_trial_kind")=="ep04_source_material_three_witnesses" and spec.get("preview_only") is True
            and spec.get("episode")=="EP04" and spec.get("scene")=="toys-01-entry"
            and spec.get("resolution")==[1080,1920] and snapshot["frame_range"]==[0,219],"Wrong exact style-only diagnostic contract")
    require(p.get("source_style_witness_scope")==scope and p.get("open_motion_issues")==issues
            and [row["range"] for row in p["ranges"]]==[[16,16],[143,143],[196,196]],
            "Never fabricate whole motion PASS for an isolated correct still")
    for ordinal,row in zip(scope,p["ranges"]):
        # Reuse original unmodified checks for every actual reviewed singleton:
        # same genuine full-snapshot byte SHA, exact identities, collision
        # dispositions, support and frustum data. No threshold/content changed.
        _unchanged_stock_physical_checks(root,{**p,"ranges":[row]},{**snapshot,"frame_range":[ordinal,ordinal]},snap_sha)

'''
 s=replace(s,a,z+a);v[n]=s
 n='production-v1-system/v1.py';s=v[n]
 a='    a=p.parse_args()\n'
 z='''    must(a.cmd in {"style-collect","init","plan","render","runner-partition","checkpoint"},
         "isolated three-frame witness runtime cannot lock, carry, finalize, compose, aggregate, restore or review stage")
    sp=read(safe(a.job,"spec.json"))
    must(sp.get("production_trial_kind")=="ep04_source_material_three_witnesses" and sp.get("preview_only") is True and
         sp.get("episode")=="EP04" and sp.get("scene")=="toys-01-entry" and sp.get("resolution")==[1080,1920] and
         sp.get("execution_policy")=="github_actions_only" and not sp.get("synthetic_fixture") and
         ((sp.get("native_blend")=="native.blend" and sp.get("output_ordinals")==[0,219]) or
          (a.cmd=="style-collect" and sp.get("native_blend")=="donor.native.blend" and sp.get("output_ordinals")==[0,0])),
         "wrong isolated EP04 real non-final two-witness profile")
    must(read(safe(a.job,sp["source_clock"]))["source_sha256"]=="bec65d22c3fa37d9287e748764ccd1527f938602351d0ecd555df628fea14e4b",
         "wrong original immutable source")
    if a.cmd=="runner-partition":
        must(a.workers==1 and a.only==["16:16","143:143","196:196"],"three exact ordinal witnesses only")
    if a.cmd=="render":
        must(a.shard=="shard-01" and a.runner_plan and a.runner_proof and not a.only and a.limit==0,
             "no direct or alternative rendering in review only runtime")
        plan0=read(a.runner_plan)
        must(plan0["core"]==[[16,16],[143,143],[196,196]] and len(plan0["shards"])==1,"exact three scoped witness plan required")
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
  assert os.environ.get('GITHUB_REF_NAME')=='jax-family-ep04-source-material-20270101'
 final=adapt(root)
 dest=a.test_emit.resolve() if a.test_emit else root
 for n,s in final.items():
  if a.test_emit:(dest/n).parent.mkdir(parents=True,exist_ok=True);assert not (dest/n).exists()
  (dest/n).write_text(s)
 print('EP04 exact source-material three-still runner: current genuine full native and corrected C/E, D/F motion remains HOLD, no stage lock; no render called.')
if __name__=='__main__':main()
