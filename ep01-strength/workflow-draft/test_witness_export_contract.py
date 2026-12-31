"""Offline fault-injection: old actual PNG fixture/rewritten temporary metadata only.

No provider call, render, public output or claim that fixture metadata is genuine.
"""
from pathlib import Path
import copy,hashlib,json,re,shutil,subprocess,sys,tempfile
import yaml
from witness_scope import WITNESS_ORDINALS,check_plan,cli_args,exact_core
from safe_witness_export import export,validated_outputs
from provider_gate import gate_expected

previous=Path(sys.argv[1]).resolve()
here=Path(__file__).resolve().parent
want=set(WITNESS_ORDINALS)
gt=here/'jax-family-strength-s01-r13-bounded-four.yml'
layout=yaml.safe_load(gt.read_text())['jobs']['ep01-strength-native']['steps']
part=next(x['run'] for x in layout if x.get('name','').startswith('Actual four '))
order=[next(i for i,s in enumerate(layout) if fn(s)) for fn in [
  lambda s:s.get('name','').startswith('Actual four '),
  lambda s:s.get('name','').startswith('Seal exact already-rendered'),
  lambda s:s.get('id')=='render_checkpoint',
  lambda s:s.get('name','').startswith('Validate and export only'),
  lambda s:s.get('with',{}).get('name')=='ep01-r13-actual-github-four-witnesses-and-receipts',
]]
assert order==sorted(set(order))
assert '"${only[@]}"' in part and "witness_scope.py" in part and not re.search(r'--only \d',part)
assert 'steps.render_checkpoint.outputs.artifact-id' in layout[order[3]]['run']
for s in layout:
 if 'run' in s:subprocess.run(['bash','-n'],input=s['run'],text=True,check=True)
args=subprocess.check_output([sys.executable,str(here/'witness_scope.py'),'--runner-partition-args'],text=True).splitlines()
assert args==cli_args() and [int(x.split(':')[0]) for x in args[1::2]]==list(WITNESS_ORDINALS)
def j(p):return json.loads(p.read_text())
def put(p,x):p.write_text(json.dumps(x,sort_keys=True)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def negative(name,fn):
 try:fn()
 except (AssertionError,KeyError,OSError,ValueError):print('REJECTED',name)
 else:raise AssertionError('unexpected fixture success: '+name)
with tempfile.TemporaryDirectory(prefix='R13-local-test-fixture-not-production-') as f:
 T=Path(f);job=T/'job';p=T/'synthetic-proof';job.mkdir();p.mkdir()
 (job/'chunks').mkdir()
 for x in previous.glob('*/render_*.png'):
  if int(x.stem.split('_')[1]) in want:
   shutil.copytree(x.parent,job/'chunks'/x.parent.name)
 shutil.copyfile(previous/'job.json',job/'job.json')
 nr=j(previous/'runner-receipt.json')
 b=j(previous/'runner-binding.json')
 plan=j(previous/'plan.json');plan['core']=exact_core();plan['shards']['shard-01']['core']=exact_core()
 put(p/'plan.json',plan);check_plan(plan)
 b['core']=exact_core();b['plan_sha256']=sha(p/'plan.json')
 rp=j(previous/'runner-proof.json');rp['plan_sha256']=b['plan_sha256'];put(p/'runner-proof.json',rp)
 b['proof_sha256']=sha(p/'runner-proof.json')
 for file in ('job-provider-readback.json','actual-provider-readback.json'):
  shutil.copyfile(previous/file,p/file)
 put(job/'runner-binding.json',b)
 nr['binding']=b;nr['frames']={k:v for k,v in nr['frames'].items() if int(k) in want};put(job/'runner-receipt.json',nr)
 ar={k:b['run'][k] for k in ('repository','workflow_commit','run_id','run_attempt','job_id')}
 ar.update(authorized_output_ordinals=list(WITNESS_ORDINALS),decision='PASS_NATIVE_FOR_V11_WITNESSES')
 put(p/'root-approval.json',ar)
 # The gate's binding also uses the same measured cardinality. Use synthetic
 # numeric/native bytes to exercise this function without real provider access.
 (job/'fixture-native').write_bytes(b'fixture native placeholder, not Blender')
 (job/'native.json').write_text('{}');(job/'donor.json').write_text('{}');(job/'contract.json').write_text('{}')
 put(job/'spec.json',{'episode':'ep01-strength','scene':'s01-home','output_ordinals':[0,149],'native_blend':'fixture-native'})
 num={'native_sha256':sha(job/'fixture-native'),'frame_range':[0,149],'method':'actual-loaded-blender-style-v1','frames':dict.fromkeys(range(150)), 'diagnostics':dict.fromkeys(range(150))}
 exp=gate_expected({'GITHUB_SHA':b['run']['workflow_commit'],'GITHUB_RUN_ID':str(b['run']['run_id']),'GITHUB_RUN_ATTEMPT':str(b['run']['run_attempt'])},job,{'job':{'id':b['run']['job_id']}},num)
 assert exp['authorized_output_ordinals']==ar['authorized_output_ordinals'] and set(exp['authorized_output_ordinals'])==want
 out=T/'fixture-export-not-production';export(job,p,out)
 actual={int(f.stem.split('_')[1]) for f in out.glob('*/render_*.png')};assert actual==want
 files=sorted(f.name for f in out.iterdir() if f.is_file());assert len(files)==7
 pngs=list((job/'chunks').glob('*/render_*.png'));assert len(pngs)==len(want)
 x=pngs[0];tmp=x.with_suffix('.missing');x.rename(tmp)
 negative('missing selected PNG',lambda:validated_outputs(job,p));tmp.rename(x)
 extra=job/'chunks'/'00000125-00000125-111111111111';extra.mkdir()
 shutil.copyfile(x,extra/'render_00000125.png')
 negative('extra unapproved PNG',lambda:validated_outputs(job,p));shutil.rmtree(extra)
 xorig=x.read_bytes();x.write_bytes(xorig[:-17])
 negative('changed actual RGB bytes',lambda:validated_outputs(job,p));x.write_bytes(xorig)
 whole=copy.deepcopy(plan);whole['core'].append([125,125])
 negative('extra old six-scope plan frame',lambda:check_plan(whole))
 shorter=copy.deepcopy(plan);shorter['shards']['shard-01']['core']=exact_core()[:3]
 negative('subshard scope disagrees with core',lambda:check_plan(shorter))
 br=copy.deepcopy(ar);br['authorized_output_ordinals']=[13,47,63,90,107,125];put(p/'root-approval.json',br)
 negative('old six-frame approval',lambda:validated_outputs(job,p));put(p/'root-approval.json',ar)
 bad=copy.deepcopy(nr);bad['binding']['core']=exact_core()[:3];put(job/'runner-receipt.json',bad)
 negative('runner metadata disagrees',lambda:validated_outputs(job,p));put(job/'runner-receipt.json',nr)
 assert set(validated_outputs(job,p)[0])==want
 print('PASS four exact original PNG data copies, calibrated per-shard/export/deep raw receipt, independent metadata checks, checkpoint-before-export enforced')
