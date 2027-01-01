"""Strict same GitHub hosted run artifact readback; no decryption or rendering."""
import argparse,hashlib,json,os,subprocess,time,zipfile
from pathlib import Path
P=argparse.ArgumentParser()
P.add_argument('--id',type=int,required=True);P.add_argument('--name',required=True)
P.add_argument('--root',type=Path,required=True);P.add_argument('--out',type=Path,required=True)
P.add_argument('--files',nargs='*');P.add_argument('--safe-witness',action='store_true')
a=P.parse_args();root=a.root.resolve();out=a.out.resolve()
assert os.environ.get('GITHUB_ACTIONS')=='true' and os.environ.get('GITHUB_REPOSITORY')=='18032010thanh-stack/jaxstory'
assert os.environ.get('RUNNER_ENVIRONMENT')=='github-hosted' and os.environ.get('RUNNER_TEMP')
run=int(os.environ['GITHUB_RUN_ID']);head=os.environ['GITHUB_SHA'];assert len(head)==40
rt=Path(os.environ['RUNNER_TEMP']).resolve();assert root.is_relative_to(rt) and out.is_relative_to(rt)
assert (a.files is not None)!=a.safe_witness
out.mkdir(mode=0o700,parents=True,exist_ok=False); assert root.is_dir()
if a.safe_witness:
 names={str(p.relative_to(root))for p in root.rglob('*')if p.is_file()}
 assert len(names)>10 and all(n.endswith(('.json','.png'))for n in names)
 assert sorted(p for p in names if p.endswith('.png')) and sorted(Path(p).name for p in names if p.endswith('.png'))==['render_00000016.png','render_00000143.png','render_00000196.png']
 assert 'runner-receipt.json' in names and 'job.json' in names
else:names=set(a.files);assert len(names)==2 and all(n.endswith(('.cms','.sha256'))for n in names)
assert all(not (root/n).is_symlink() and (root/n).is_file() for n in names)
def sha(path):
 with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def gh(endpoint,dest,t):
 with dest.open('wb')as q:
  r=subprocess.run(['gh','api',endpoint],stdout=q,stderr=subprocess.PIPE,timeout=t)
 return r.returncode==0
endpoint='repos/18032010thanh-stack/jaxstory/actions/artifacts/'+str(a.id)
Z=out/'github-retrieved.zip';M=out/'github-metadata.json';done=False
for i in range(12):
 try:done=gh(endpoint,M,15) and gh(endpoint+'/zip',Z,45)
 except subprocess.TimeoutExpired:done=False
 if done:
  d=json.loads(M.read_text());assert d['id']==a.id and d['name']==a.name and not d['expired']
  assert d['workflow_run']['id']==run and d['workflow_run']['head_sha']==head and d['digest']=='sha256:'+sha(Z)
  assert Z.stat().st_size==d['size_in_bytes']
  with zipfile.ZipFile(Z)as z:
   fs=[x for x in z.infolist()if not x.is_dir()]
   assert len(fs)==len(names) and {x.filename for x in fs}==names
   receipts=[]
   for n in sorted(names):
    x=root/n;info=z.getinfo(n);assert x.stat().st_size==info.file_size and 0<info.file_size<=550_000_000
    with z.open(info,'r')as f:actual=hashlib.file_digest(f,'sha256').hexdigest()
    assert actual==sha(x),(n,'same-run artifact byte drift')
    receipts.append({'file':n,'sha256':actual,'bytes':info.file_size})
  print(json.dumps({'same_exact_run':run,'workflow_commit':head,'artifact_id':a.id,'artifact_name':a.name,'zip_sha256':sha(Z),'verified_files':receipts},indent=2))
  break
 time.sleep(10)
else:raise SystemExit('Exact same-run GitHub artifact could not be restored and verified')
