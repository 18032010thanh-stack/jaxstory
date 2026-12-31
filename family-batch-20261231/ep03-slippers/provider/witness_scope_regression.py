"""Synthetic manifest/receipt QA only, no real provider, no Blender, no final picture."""
import hashlib,json,shutil,sys,tempfile,subprocess
from pathlib import Path
from PIL import Image
import yaml
import witness_scope,provider_gate,safe_witness_export
here=Path(__file__).resolve().parent
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def wr(p,d):p.write_text(json.dumps(d,indent=2)+'\n')
def fixture(where,frames=(0,),wrong_plan=False,wrong_receipt=False):
 j=where/'job';p=where/'proof';j.mkdir(parents=True);p.mkdir()
 wr(j/'job.json',{'synthetic_fixture_only':True,'not_actual_provider':True})
 core=[[x,x]for x in ((0,49,90)if wrong_plan else witness_scope.ORDINALS)]
 binding={'fixture_test_only':True,'core':core,'job_sha256':H(j/'job.json')}
 wr(j/'runner-binding.json',binding);wr(p/'plan.json',{'fixture_test_only':True,'core':core,'shards':[{'id':'shard-01'}]})
 for n in ('job-provider-readback.json','runner-proof.json','actual-provider-readback.json'):
  wr(p/n,{'fixture_test_only':True,'not_actual_provider':True})
 rows={}
 for f in frames:
  d=j/'chunks'/f'{f:08d}-{f:08d}-synthetic';d.mkdir(parents=True)
  x=d/f'render_{f:08d}.png'
  # Flat-color synthetic IO/receipt fixture only. Never sent or treated as production video/visual.
  Image.new('RGB',(1080,1920),(f%255,37,91)).save(x)
  with Image.open(x)as im:rgb=hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()
  rows[str(f)]={'file_sha256':H(x),'rgb_sha256':rgb}
  item={'file':x.name,'file_sha256':H(x),'decoded_rgb_sha256':rgb,'width':1080,'height':1920}
  wr(d/'receipt.json',{'fixture_test_only':True,'first':f,'last':f,'recorded_count':1,'frames':{str(f):item},'lock_sha256':binding['job_sha256']})
 if wrong_receipt:rows['49']={'file_sha256':'0'*64,'rgb_sha256':'0'*64}
 wr(j/'runner-receipt.json',{'fixture_test_only':True,'binding':binding,'frames':rows})
 return j,p
tests={}
with tempfile.TemporaryDirectory(prefix='ep03-synthetic-witness-regression-')as temp:
 q=Path(temp)
 j,p=fixture(q/'positive');result=safe_witness_export.export(j,p,q/'positive/out')
 assert result==[0] and len(list((q/'positive/out').rglob('*.png')))==1
 tests['synthetic_positive_exact_one_export']=True
 for key,args in [('unexpected_previous_scope_png',((0,49,90),False,False)),('missing_png',((),False,False)),('stale_three_frame_plan',((0,),True,False)),('stale_three_frame_receipt',((0,),False,True))]:
  j,p=fixture(q/key,*args)
  try:safe_witness_export.export(j,p,q/key/'out')
  except (AssertionError,ValueError):tests[key+'_rejected']=not(q/key/'out').exists()
  else:raise AssertionError(key+' unexpectedly accepted')
 j,p=fixture(q/'tamper');x=next((j/'chunks').rglob('render_00000000.png'));Image.new('RGB',(1080,1920),(251,3,5)).save(x)
 try:safe_witness_export.export(j,p,q/'tamper/out')
 except AssertionError:tests['tampered_picture_rejected_before_packaging']=not(q/'tamper/out').exists()
 else:raise AssertionError('tampered fixture accepted')
 # Exercise real gate_expected pure input binding, no environment or provider calls.
 g=q/'gate-shape-fixture';g.mkdir();(g/'synthetic.bin').write_bytes(b'fixture, no Blender or actual native')
 wr(g/'native.json',{'synthetic_fixture_only':True});wr(g/'spec.json',{'episode':'ep03-slippers','scene':'s01','output_ordinals':[0,163],'native_blend':'synthetic.bin'})
 expected=provider_gate.gate_expected({'GITHUB_SHA':'0'*40,'GITHUB_RUN_ID':'0','GITHUB_RUN_ATTEMPT':'0'},g,{'job':{'id':0}},{'native_sha256':H(g/'synthetic.bin'),'frame_range':[0,163]})
 assert expected['authorized_output_ordinals']==[0]
 tests['pure_gate_expected_exact_scope']=True
 bad={**expected,'authorized_output_ordinals':[0,49,90]}
 try:provider_gate.validate_approval(bad,expected)
 except RuntimeError as e:assert 'does not bind' in str(e);tests['stale_three_count_gate_rejected']=True
 else:raise AssertionError('old authorization scope not rejected')
 # The workflow itself reads that same constant in its partition command.
 cli=subprocess.check_output([sys.executable,str(here/'witness_scope.py')],text=True).split()
 assert cli==['0'];tests['scope_cli_actual_one']=True
 y=yaml.safe_load((here/'gha-v11-s01-r27-one-bounded-proposed.yml').read_text())
 steps=next(iter(y['jobs'].values()))['steps']
 i=next(i for i,s in enumerate(steps)if 'runner-partition' in s.get('run','') and 'runner-partition' in s['run'])
 assert 'witness_scope.py' in steps[i]['run'] and 'test "${#admitted[@]}" -eq 1' in steps[i]['run'] and 'test "${admitted[0]}" -eq 0' in steps[i]['run'] and not '--only 49:49' in steps[i]['run']
 k=next(i for i,s in enumerate(steps)if s.get('id')=='witness_backup')
 e=next(i for i,s in enumerate(steps)if 'safe_witness_export.py' in s.get('run',''))
 u=next(i for i,s in enumerate(steps)if s.get('with',{}).get('name')=='ep03-v11-s01-actual-github-one-shade-retake-witness-and-receipts')
 assert i<k<e<u and 'checkpoint "$job"' in steps[i]['run'] and 'safe_witness_export.py' not in steps[i]['run']
 tests['actual_workflow_partition_then_encrypted_checkpoint_upload_then_packaging']=True
 assert all(tests.values())
 out={'scope':'synthetic receipt/IO regression only, not a producer approval, renderer result or actual provider fixture; no synthetic image retained or published','expected_output_ordinals':list(witness_scope.ORDINALS),'checks':tests,'check_count':len(tests)}
print(json.dumps(out,indent=2))
