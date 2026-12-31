"""Pin the exact reviewed R13 S01 content, separately from current provider identity."""
import copy,hashlib,json,sys
from pathlib import Path
GOOD_SCOPE=[0,149]
ACCEPTED=[13,63,90,107]
NORM={
 'native.json':('native_sha256',),
 'donor.json':('native_sha256',),
 'contract.json':('donor_snapshot_sha256','project.canonical_donor_evidence.sha256'),
 'cinematic.json':(),
 'source-roles-evidence.json':(),
 'actual-candidate-visibility.json':('native_sha256','input_numeric_sha256'),
 'actual-face-and-prop-bounds.json':('native_sha256',),
 'source-cues-native-review.json':('native_sha256',),
 'fridge-focused-native-physical.json':('native_sha256',),
 'live-misc-surface-proof.json':('actual_native_sha256',),
 'native-story-prop-proof.json':('native_sha256',),
 'weak_section_closure.json':('basis_sha256',),
 'ceiling-source-cues.json':('native_sha256',),
}
def need(q,msg):
 if not q:raise ValueError(msg)
def load(p):
 need(p.is_file() and not p.is_symlink(),'missing exact file: '+p.name)
 return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def canonical(obj):
 return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def selected(doc,path):
 parts=path.split('.');x=doc
 for key in parts[:-1]:x=x[key]
 return x,parts[-1]
def normalized(doc,n):
 ans=copy.deepcopy(doc)
 for p in NORM[n]:
  x,k=selected(ans,p)
  need(k in x,'missing native binding field '+n+':'+p)
  v=x.pop(k);[need(c in '0123456789abcdef','bad binding char') for c in v]
  need(len(v)==64,'wrong binding length')
 return ans
def verify(job,baseline):
 lock=load(baseline);spec=load(job/'spec.json')
 scope=spec['output_ordinals']
 need(scope==GOOD_SCOPE and spec['episode']=='ep01-strength' and spec['scene']=='s01-home','whole motion only current 0–149 S01')
 need(spec['resolution']==[1080,1920] and spec['engine']=='CYCLES','wrong lock appearance target')
 ng=sha(job/spec['native_blend']); neutral=sha(job/'cast-neutral-bound.blend'); docs={n:load(job/n) for n in NORM}
 raw_sha=sha(job/'native.json'); donor_sha=sha(job/'donor.json')
 src=docs['native.json']
 need(src['method']=='actual-loaded-blender-style-v1' and src['fps']=='30/1' and src['frame_range']==scope and src['blender_first_frame']==1,'whole reopened picture proof required')
 expected=set(map(str,range(150)))
 need(set(src['frames'])==set(src['cinematic'])==set(src['diagnostics'])==expected,'mandatory actual 150 coverage')
 need(src['actor_identities']==docs['donor.json']['actor_identities'],'exact separately prepared protected actor neutral state')
 need(docs['contract.json']['donor_snapshot_sha256']==donor_sha,'contract not tied to current true local actor evidence')
 need(docs['contract.json']['project']['canonical_donor_evidence']['sha256']==sha(job/'canonical-donor-evidence.json'),'wrong approved donor evidence binding')
 need(docs['contract.json']['source_sha256']==lock['source_sha256'] and docs['contract.json']['source_clock_sha256']==sha(job/'source-clock.json'),'different user reference/clock')
 actual={}
 for n,doc in docs.items():
  for field in NORM[n]:
   x,k=selected(doc,field)
   if field in ('native_sha256','actual_native_sha256','basis_sha256'):
    need(x[k]==(neutral if n=='donor.json' else ng),'native binding mismatch '+n)
   elif n=='actual-candidate-visibility.json':
    need(x[k]==raw_sha,'physical visibility belongs to another numeric snapshot')
  actual[n]=canonical(normalized(doc,n))
 need(lock['scope']==GOOD_SCOPE and lock['accepted_witness_ordinals']==ACCEPTED and set(lock['approved_normalized_json'])==set(NORM),'bad exact approved R13 lock')
 stale=[k for k,v in actual.items() if lock['approved_normalized_json'][k]!=v]
 need(not stale,'NOT reviewed exact R13 content '+repr(stale))
 return {'schema':1,'state':'EXACT_REVIEWED_R13_REHYDRATED_WITH_FRESH_NATIVE_ID','scope':scope,'native_sha256':ng,'snapshot_sha256':raw_sha,
  'donor_snapshot_sha256':donor_sha,'contract_sha256':sha(job/'contract.json'),'prior_r13_lock_sha256':sha(baseline),
  'pure_rehydrated_content_checks':actual,'fresh_independent_provider_and_full_motion_review_still_required':True}
def check_runtime(job):
 lock=load(job/'r13-whole-motion-witness-lock.json')
 current=load(job/'job.json')
 want=lock['accepted_actual_render_runtime']
 need(set(want)=={'blender_binary','cinematic_guard','family_policy','pillow_version','pinned_receipt_helper',
                 'python_tool','runner_policy','style_collector','style_guard','worker'},'runtime pin inventory changed')
 need(current['tools']==want,'actual Blender binary, pinned render tool, helper or evidence reader differs from approved R13')
 need(current['spec']['engine']=='CYCLES' and current['spec']['resolution']==[1080,1920] and current['spec']['output_ordinals']==GOOD_SCOPE,'actual scoped runtime output differs')
 return current

if __name__=='__main__':
 job,baseline,out=map(Path,sys.argv[1:])
 answer=verify(job,baseline)
 need(not out.exists(),'do not overwrite current evidence')
 out.write_text(json.dumps(answer,indent=2)+'\n')
 jd=job/'spec.json'; spec=load(jd)
 for path in (baseline,out):
  n=path.resolve().relative_to(job.resolve()).as_posix()
  need(n not in spec['dependencies'],'scope proof was already locked')
  spec['dependencies'].append(n)
 jd.write_text(json.dumps(spec,indent=2)+'\n')
 print('Verified actual fresh state equals all reviewed 150-frame R13 geometry/motion/materials and active art; no picture/approval claim.')
