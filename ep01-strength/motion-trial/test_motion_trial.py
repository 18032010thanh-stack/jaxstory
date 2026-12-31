"""Offline fixture-only pin, packaging and failure tests. No new image/video rendering."""
import copy,gzip,json,re,shutil,subprocess,sys,tempfile
from pathlib import Path
import yaml
from motion_equivalence import NORM,ACCEPTED,GOOD_SCOPE,canonical,normalized,verify,sha,check_runtime
from motion_trial_mux import verified

here=Path(__file__).resolve().parent
previous=Path(sys.argv[1]).resolve()
source_clock=Path(sys.argv[2]).resolve()
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True)+'\n')
def load(p):return json.loads(p.read_text())
def reject(what,fn):
 try:fn()
 except (AssertionError,ValueError,KeyError,OSError):print('REJECTED',what)
 else:raise RuntimeError('fixture wrong PASS: '+what)
# Unsupported exposure of raw scene fixtures is prevented by running with no
# external API/network helper. Artifacts purpose is only shape/metadata QA.
workflow=(here/'jax-family-strength-s01-motion-trial.yml').read_text()
job_recipe=yaml.safe_load(workflow)['jobs']['ep01-strength-native']
steps=job_recipe['steps']
artifact_name=job_recipe['env']['A1_MOTION_PRERENDER_ARTIFACT_NAME']
assert artifact_name=='ep01-r13-S01-whole-motion-pre-render-ciphertext-only'
byid={q['id']:q for q in steps if 'id' in q}
assert byid['checkpoint']['with']['name']=='${{ env.A1_MOTION_PRERENDER_ARTIFACT_NAME }}'
assert byid['partial_motion_checkpoint']['with']['name']=='ep01-r13-S01-first75-protected-checkpoint-ciphertext-only'
assert byid['full_motion_checkpoint']['with']['name']=='ep01-r13-S01-all150-rendered-checkpoint-ciphertext-only'
readback=next(q for q in steps if q.get('name','').startswith('Read back the exact uploaded checkpoint'))
assert readback['env']['CHECKPOINT_ARTIFACT_ID']=='${{ steps.checkpoint.outputs.artifact-id }}'
assert "assert p['name']==os.environ['A1_MOTION_PRERENDER_ARTIFACT_NAME']" in readback['run']
assert "expected={'checkpoint.tar.zst.cms','checkpoint.sha256'}" in readback['run']
assert 'ep01-s01-exact-native-checkpoint-ciphertext-only' not in workflow
assert 'partial-motion75.tar.zst.cms' in byid['partial_motion_checkpoint']['with']['path']
assert 'whole-motion150.tar.zst.cms' in byid['full_motion_checkpoint']['with']['path']
for q in steps:
 if 'run' in q:subprocess.run(['bash','-n'],input=q['run'],text=True,check=True)
order={k:next(i for i,q in enumerate(steps) if test(q)) for k,test in [
 ('core',lambda q:'runner-partition' in q.get('run','') and '--only 0:149' in q.get('run','')),
 ('partial',lambda q:q.get('id')=='partial_motion_checkpoint'),
 ('tail',lambda q:'render' in q.get('run','') and '--only 75:149' in q.get('run','')),
 ('full',lambda q:q.get('id')=='full_motion_checkpoint'),
 ('mux',lambda q:'motion_trial_mux.py' in q.get('run',''))]}
assert list(order.values())==sorted(set(order.values()))
assert 'steps.full_motion_checkpoint.outputs.artifact-id' in steps[order['mux']]['run']

with tempfile.TemporaryDirectory(prefix='R13-motion-contract-fixture-only-') as f:
 P=Path(f);J=P/'fake-job';J.mkdir();F=P/'fake-proof';F.mkdir()
 (J/'fixture-native.blend').write_bytes(b'synthetic bytes; never a Blender file')
 (J/'cast-neutral-bound.blend').write_bytes(b'synthetic neutral bytes; test only')
 ni=sha(J/'fixture-native.blend');ne=sha(J/'cast-neutral-bound.blend')
 shutil.copyfile(source_clock,J/'source-clock.json')
 dump(J/'canonical-donor-evidence.json',{'fixture_only':True})
 docs={}
 for n in NORM:
  docs[n]=json.loads(gzip.decompress((previous/'actual'/'native-numeric.json.gz').read_bytes())) if n=='native.json' else load(previous/'actual'/n)
  for k in NORM[n]:
   target=docs[n];tail=k.split('.')
   for part in tail[:-1]:target=target[part]
   if k in ('native_sha256','actual_native_sha256','basis_sha256'):target[tail[-1]]=ne if n=='donor.json' else ni
   elif k=='input_numeric_sha256':target[tail[-1]]=sha(J/'native.json')
   elif k=='donor_snapshot_sha256':target[tail[-1]]=sha(J/'donor.json')
   elif k=='project.canonical_donor_evidence.sha256':target[tail[-1]]=sha(J/'canonical-donor-evidence.json')
  dump(J/n,docs[n])
 dump(J/'spec.json',{'episode':'ep01-strength','scene':'s01-home','native_blend':'fixture-native.blend','output_ordinals':GOOD_SCOPE,'resolution':[1080,1920],'engine':'CYCLES'})
 lock=here/'r13-whole-motion-witness-lock.json'
 proof=verify(J,lock);assert proof['scope']==GOOD_SCOPE and len(proof['pure_rehydrated_content_checks'])==13
 bad=copy.deepcopy(docs['native.json']);bad['frames']['90']['fixed']['active_camera']='different shot';dump(J/'native.json',bad)
 reject('other reviewed camera even if everything else unchanged',lambda:verify(J,lock));dump(J/'native.json',docs['native.json'])
 bad=copy.deepcopy(docs['ceiling-source-cues.json']);bad['scoped_upper_room_rays'][0]['results'][0]['first_hit']=None;dump(J/'ceiling-source-cues.json',bad)
 reject('source-critical ceiling ray different',lambda:verify(J,lock));dump(J/'ceiling-source-cues.json',docs['ceiling-source-cues.json'])
 bad=copy.deepcopy(docs['live-misc-surface-proof.json']);bad['rows'][0]['actual_visible_roles']={};dump(J/'live-misc-surface-proof.json',bad)
 reject('active face branch changed',lambda:verify(J,lock));dump(J/'live-misc-surface-proof.json',docs['live-misc-surface-proof.json'])
 variant=load(J/'spec.json');variant['output_ordinals']=[13,107];dump(J/'spec.json',variant)
 reject('old still-like crop instead of full source scene',lambda:verify(J,lock));variant['output_ordinals']=GOOD_SCOPE;dump(J/'spec.json',variant)
 # Exercise full exactly-150 packaging validation without synthesizing new media:
 # link an old genuine image into 150 numbered offline fixture locations.
 old=previous/'witness'/'actual'
 png=next(old.glob('*/render_00000013.png'));g=load(png.parent/'receipt.json')['frames']['13']
 for k in (('job.json',J),('job-provider-readback.json',F)):
  shutil.copyfile(old/k[0],k[1]/k[0])
 shutil.copyfile(lock,J/'r13-whole-motion-witness-lock.json')
 actual_runtime=check_runtime(J)
 wrong=copy.deepcopy(actual_runtime);wrong['tools']['worker']='0'*64
 dump(J/'job.json',wrong);reject('other actual render worker binary/source',lambda:check_runtime(J));shutil.copyfile(old/'job.json',J/'job.json')
 p=load(old/'plan.json');p['core']=[GOOD_SCOPE];p['shards']={'shard-01':{'core':[GOOD_SCOPE],'anchor':0}}
 dump(F/'plan.json',p)
 b=load(old/'runner-binding.json');b['core']=[GOOD_SCOPE];b['anchor']=0;b['plan_sha256']=sha(F/'plan.json')
 rp=load(old/'runner-proof.json');rp['plan_sha256']=b['plan_sha256'];dump(F/'runner-proof.json',rp);b['proof_sha256']=sha(F/'runner-proof.json')
 dump(J/'runner-binding.json',b)
 app={k:b['run'][k] for k in ('repository','workflow_commit','run_id','run_attempt','job_id')}
 app.update(decision='PASS_NATIVE_FOR_V11_WHOLE_MUTED_MOTION_TRIAL',authorized_output_range=GOOD_SCOPE)
 dump(F/'root-approval.json',app)
 rr={'binding':b,'status':'runner_output_pending_external_provider_verification','frames':{}}
 for a,z in ((0,74),(75,149)):
  d=J/'chunks'/f'{a:08d}-{z:08d}-1234567890ab';d.mkdir(parents=True)
  rows={}
  for i in range(a,z+1):
   n=f'render_{i:08d}.png'; p=d/n
   # Existing prior image bytes only. shutil.copy2 rather than symlink because
   # the real validator is intentionally required to reject symlinks.
   shutil.copy2(png,p)
   rows[str(i)]={**g,'file':n}
   rr['frames'][str(i)]={'file_sha256':g['file_sha256'],'rgb_sha256':g['decoded_rgb_sha256']}
  dump(d/'receipt.json',{'first':a,'last':z,'frames':rows})
 dump(J/'runner-receipt.json',rr)
 files,r,ap=verified(J,F);assert len(files)==150 and len(r)==150
 at=files[149];tmp=at.with_suffix('.fixture-absent');at.rename(tmp)
 reject('one missing picture near last scene frame',lambda:verified(J,F));tmp.rename(at)
 backup=load(F/'root-approval.json');oldscope={**backup,'authorized_output_range':[13,107]};dump(F/'root-approval.json',oldscope)
 reject('noncurrent authorized motion range',lambda:verified(J,F))
 print('PASS exact normalized complete scope; rejects changed camera/roof/Misc/scope, validates all 150 fixture file/RGB receipts. No video encode or production action in fixture.')
