"""Exact verified collector acceleration; same untouched actual R13 native.
Run both genuine neutral and full target under one selected collector before any init/lock.
If cache collection errors, rerun both with byte-pinned stock reference, recording actual tool selection.
No automatic physical approval and no renderer."""
from pathlib import Path
import argparse,hashlib,json,os,shutil,subprocess,sys,time
P=argparse.ArgumentParser();P.add_argument('--system',type=Path,required=True);P.add_argument('--neutral',type=Path,required=True);P.add_argument('--job',type=Path,required=True);P.add_argument('--threads',type=int,default=3);a=P.parse_args()
assert os.environ.get('GITHUB_ACTIONS')=='true' and os.environ.get('GITHUB_REPOSITORY')=='18032010thanh-stack/jaxstory'
system=a.system.resolve();neutral=a.neutral.resolve();job=a.job.resolve();assert 1<=a.threads<=4
C='d266afa893705931f38fb8b206e8b9c06ab86f7ce54d9b1f82f24c0337d5ce4a'
R='93d240097da05f27f310f1b948bb25a47719b2d36bb1a8697d0186449a3f0dd1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
cache=system/'style_collect.py';stock=system/'style_collect_stock_reference.py';v=system/'v1.py'
assert sha(cache)==C and sha(stock)==R
assert neutral.is_dir() and job.is_dir() and not (job/'job.json').exists() and not (job/'manifest.json').exists()
q=neutral/'donor.json';r=job/'native.json';receipt=job/'collector-receipt.json'
assert not q.exists() and not r.exists() and not receipt.exists()
ni=neutral/'native.blend';ji=job/'native.blend';source=[sha(ni),sha(ji)]
attempts=[]
def collect(stage):
 start=time.monotonic()
 data={'collector':stage,'actual_code_sha256':sha(cache),'steps':[]}
 attempts.append(data)
 for root,dst in [(neutral,q),(job,r)]:
  t=time.monotonic()
  command=[sys.executable,str(v),'style-collect',str(root),str(dst),'--threads',str(a.threads)]
  result=subprocess.run(command,check=False)
  data['steps'].append({'output':dst.name,'returncode':result.returncode,'elapsed_seconds':round(time.monotonic()-t,3)})
  if result.returncode:
   data['elapsed_seconds']=round(time.monotonic()-start,3)
   return False
  d=read(dst)
  if d['method']!='actual-loaded-blender-style-v1' or d['native_sha256']!=sha(root/'native.blend'):
   raise RuntimeError('Collector returned wrong loaded native evidence, HOLD no fallback')
  if root==neutral and d['frame_range']!=[0,0] or root==job and d['frame_range']!=[0,163]:
   raise RuntimeError('Wrong actual collector frame scope, HOLD no fallback')
 data['elapsed_seconds']=round(time.monotonic()-start,3);return True
if collect('byte_verified_exact_cache'):
 selected='byte_verified_exact_cache'
else:
 # Cache execution error only; preserve partial evidence as diagnostic, not current approved basis.
 # Use exact stock on BOTH current native scopes before any init, so v1.tools records actual used code.
 for x in (q,r):
  if x.exists():
   refused=x.with_name(x.name+'.cache-failed-unapproved')
   assert not refused.exists()
   x.rename(refused)
 shutil.copyfile(stock,cache)
 assert sha(cache)==R
 if not collect('stock_reference_fallback'):
  raise RuntimeError('Both exact cache and stock actual collector failed; no provider approval or render')
 selected='stock_reference_fallback'
assert [sha(ni),sha(ji)]==source,'Actual native changed during collection'
assert q.is_file() and r.is_file()
data={'status':'actual collector selected and both numeric scopes collected; independent QA/Root pending','verified_cache_code_sha256':C,'stock_reference_code_sha256':R,'selected_collector':selected,'actual_selected_code_sha256':sha(cache),'actual_neutral_native_sha256':source[0],'actual_target_native_sha256':source[1],'actual_neutral_snapshot_sha256':sha(q),'actual_target_snapshot_sha256':sha(r),'attempts':attempts,'provider_run_id':int(os.environ['GITHUB_RUN_ID']),'provider_run_attempt':int(os.environ['GITHUB_RUN_ATTEMPT']),'workflow_head':os.environ['GITHUB_SHA']}
receipt.write_text(json.dumps(data,indent=2)+'\n')
print('Both genuine provider scopes collected under same selected code:',selected,sha(cache),flush=True)
