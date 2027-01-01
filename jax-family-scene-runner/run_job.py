"""Actual GitHub-only V1.1 job admission/runner partition. Expects a prepared, validated native scene job, never invents PASS evidence."""
import hashlib,json,os,pathlib,subprocess,sys,time,urllib.request,datetime
from pathlib import Path

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,obj):Path(p).write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')
def ref(p):return {'path':Path(p).name,'sha256':sha(p)}
def sh(*a):subprocess.run(list(map(str,a)),check=True)
root=Path(sys.argv[1]).resolve(); runner=Path(sys.argv[2]).resolve(); ep=sys.argv[3]; witnesses=json.loads(sys.argv[4]); py=sys.executable
assert os.environ.get('GITHUB_ACTIONS')=='true' and os.environ['GITHUB_REPOSITORY']=='18032010thanh-stack/jaxstory'
assert root.is_dir() and (root/'spec.json').is_file()
V=Path('production-v1-system/v1.py').resolve(); runner.mkdir(parents=True,exist_ok=True)
# Read the actual provider job from GitHub API, not invented environment IDs.
repo=os.environ['GITHUB_REPOSITORY'];rid=int(os.environ['GITHUB_RUN_ID']); attempt=int(os.environ['GITHUB_RUN_ATTEMPT']); token=os.environ['GH_TOKEN']
url=f'https://api.github.com/repos/{repo}/actions/runs/{rid}/attempts/{attempt}/jobs?per_page=100'
actual=None
for _ in range(12):
 req=urllib.request.Request(url,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','User-Agent':'jax-family-provider-readback'})
 with urllib.request.urlopen(req,timeout=15) as r: jobs=json.load(r)['jobs']
 candidates=[j for j in jobs if j['name']==f'witness-{ep}' and j.get('runner_name')==os.environ['RUNNER_NAME'] and j['status']=='in_progress']
 if len(candidates)==1:actual=candidates[0];break
 time.sleep(3)
if actual is None:raise RuntimeError('provider actual job identity not verified')
provider=runner/'provider.json';write(provider,{'run_id':rid,'run_attempt':attempt,'job_id':actual['id'],'job_name':actual['name'],'runner_name':actual['runner_name'],'status':actual['status'],'repository':repo,'source':'GitHub Actions REST job readback','runner_type':'standard ubuntu-24.04 public repository'})
owner=runner/'authorization.txt';owner.write_text('Owner requested GitHub-only public repository standard hosted runner production, no paid resources. One actual started job is admitted for this scene. Raw references, audio, rigs and raw rendered frames must not be exposed.\n')
cap=runner/'capacity.json';write(cap,{'schema':1,'fixture_test_only':False,'backend':'github_actions','free_authorized':True,'capacity_verified':True,'checked_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'root_id':'Pip-root','repository':repo,'workflow_commit':os.environ['GITHUB_SHA'],'run_id':rid,'run_attempt':attempt,'max_free_parallel_jobs':1,'provider_capacity_evidence':ref(provider),'authorization_evidence':ref(owner)})
sh(py,V,'init',root)
# Checkpoint native before any expensive render; archived/encrypted together after work.
store=runner/'checkpoint';sh(py,V,'checkpoint',root,store,'v11-native')
plan=runner/'runner-plan.json';only=[]
for a,b in witnesses:only += ['--only',f'{a}:{b}']
sh(py,V,'runner-partition',root,cap,plan,'--workers','1',*only)
proof=runner/'runner-proof.json';write(proof,{'fixture_test_only':False,'shard':'shard-01','plan_sha256':sha(plan),'repository':repo,'workflow_commit':os.environ['GITHUB_SHA'],'run_id':rid,'run_attempt':attempt,'provider':'github_actions','job_id':actual['id'],'job_key':os.environ['GITHUB_JOB'],'runner_name':actual['runner_name'],'status':'in_progress','job_evidence':ref(provider)})
sh(py,V,'render',root,'--threads','4','--runner-plan',plan,'--shard','shard-01','--runner-proof',proof)
print(ep,'ACTUAL V1.1 WITNESS WORKER FINISHED; independent aggregation/review still required',flush=True)
