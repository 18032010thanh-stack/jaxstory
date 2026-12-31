"""Offline stock partial/resume checkpoint test. No Blender render/production action.

Inputs use a previously generated GitHub public fixture PNG, never a new raster.
Only the Blender subprocess and native opening are mocked. The pinned stock
runner plan/bind, run_render range/resume logic, receipt CLI, deep scanning,
same-shard sealer and checkpoint operations are real and unchanged.
"""
import hashlib,json,os,re,shutil,subprocess,sys,tempfile,types,zipfile
from pathlib import Path
from unittest.mock import patch
from PIL import Image

P=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(P))
import v1
pin='684db5545c178356e17bc5ff816e7f5204aca3a7f57744adf71defadd19c0abb'
assert hashlib.sha256((P/'v1.py').read_bytes()).hexdigest()==pin
orig=subprocess.run
def j(p):return json.loads(p.read_text())
def put(p,x):p.write_text(json.dumps(x,sort_keys=True)+'\n')
def ref(p):return {'path':p.name,'sha256':v1.digest(p)}
with tempfile.TemporaryDirectory(prefix='A1-offline-150-stock-fixture-never-actual-') as td:
 T=Path(td);J=T/'job';J.mkdir();D=T/'staged-proof';D.mkdir();store=T/'checkpoint'
 fixture=T/'existing-public-fixture.png'
 with zipfile.ZipFile(Path(sys.argv[2])) as z:
  matches=[n for n in z.namelist() if n.endswith('/render_00000000.png')]
  assert len(matches)==1
  fixture.write_bytes(z.read(matches[0]))
 with Image.open(fixture) as im: dims=list(im.size)
 # No scene source or authored native is loaded by this offline fixture.
 spec={'workflow':'synthetic_fixture','synthetic_fixture':True,'output_ordinals':[0,149],
       'resolution':dims,'native_blend':'unused-fixture.blend','blender_first_frame':1}
 assert v1.family.fixture(spec)
 (J/'unused-fixture.blend').write_bytes(b'fixture placeholder is never opened, no native assets')
 job={'schema':1,'spec':spec,'files':{'unused-fixture.blend':v1.digest(J/'unused-fixture.blend')}}
 put(J/'job.json',job);jobsha=v1.digest(J/'job.json')
 ack=D/'fixture-cap.json';act=D/'fixture-prov.json'
 put(ack,{'fixture_label':'fabricated policy inputs only, never real provider proof'})
 put(act,{'fixture_label':'fabricated provider identity only, no network'})
 info={'fixture_test_only':True,'result':'test synthetic partial checkpoints only','run_id':1,
        'workflow_commit':'a'*40,'run_attempt':1,'repository':'18032010thanh-stack/jaxstory'}
 c={'schema':1,'fixture_test_only':True,'backend':'github_actions','free_authorized':True,
    'capacity_verified':True,'checked_at_utc':'test-fixture','root_id':'fixture-only','repository':info['repository'],
    'workflow_commit':info['workflow_commit'],'run_id':1,'run_attempt':1,'max_free_parallel_jobs':1,
    'provider_capacity_evidence':ref(act),'authorization_evidence':ref(ack)}
 cap=D/'capacity.json';put(cap,c)
 plan=D/'plan.json';put(plan,v1.runners.make_plan(jobsha,[0,149],list(range(150)),cap,1,True,[[0,149]]))
 q=D/'runner-proof.json';put(q,{'fixture_test_only':True,'shard':'shard-01','plan_sha256':v1.digest(plan),'repository':info['repository'],
   'workflow_commit':info['workflow_commit'],'run_id':1,'run_attempt':1,'provider':'github_actions','job_id':1,'job_key':'fixture',
   'runner_name':'fixture not actual provider','status':'in_progress','job_evidence':ref(act)})
 only_calls=[]
 def simulated_run(cmd,*args,**kw):
  argv=[str(x) for x in cmd]
  if Path(argv[0]).name!='blender':return orig(cmd,*args,**kw)
  i=argv.index('--');staging=Path(argv[i+2]);groups=json.loads(argv[i+3]);only_calls.append(groups)
  for a,b in groups:
   target=staging/f'{a:08d}-{b:08d}';target.mkdir()
   for n in range(a,b+1):shutil.copyfile(fixture,target/f'render_{n:08d}.png')
  return types.SimpleNamespace(returncode=0)
 with patch.object(v1,'load_job',lambda root,**kwargs:job),patch.object(v1,'exe',lambda name: Path(name)),patch.object(subprocess,'run',simulated_run):
  a=v1.run_render(J,4,0,['0:74'],plan,'shard-01',q)
  assert a['rendered']==75 and a['missing']==[[75,149]],a
  snap=v1.checkpoint(J,store,'offline-block75')
  assert snap['verified']==75 and snap['missing']==[[75,149]]
  e=v1.plan(J,deep=True)
  assert not e['complete'] and e['verified']==75
  assert not (J/'runner-receipt.json').exists(),'partial shard should not be sealed'
  partial_bind=v1.digest(J/'runner-binding.json')
  b=v1.run_render(J,4,0,['75:149'],plan,'shard-01',q)
  assert b['rendered']==75 and b['verified']==150 and b['missing']==[]
  assert partial_bind==v1.digest(J/'runner-binding.json') and only_calls==[[[0,74]],[[75,149]]]
  e=v1.plan(J,deep=True)
  assert e['complete'] and e['verified']==150 and not e['missing']
  r=j(J/'runner-receipt.json')
  assert set(map(int,r['frames']))==set(range(150)) and r['status']=='fixture_only'
  snap=v1.checkpoint(J,store,'offline-whole150')
  assert snap['verified']==150 and snap['missing']==[]
 print('PASS unchanged stock v1',pin,'partial first75 checkpoint/no complete receipt, identical same-shard first+next binding, next75 correctly seals whole150, deep continued raw RGB + final checkpoint; no Blender subprocess invoked.')
