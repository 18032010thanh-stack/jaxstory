"""One GitHub Actions standard runner; isolated public primitive fixture A/B."""
import argparse, hashlib, json, os, re, shutil, statistics, subprocess, sys, time
from pathlib import Path
HERE=Path(__file__).resolve().parent
WS=Path.cwd().resolve()
SYS=WS/'production-v1-system'
sys.path.insert(0,str(SYS))
import v1
WORKER_LOCK='3a3699fede580e09723d8678e2655eff0a29d87a6eeaedf7f38f33c57d98da4b'
V1_LOCK='684db5545c178356e17bc5ff816e7f5204aca3a7f57744adf71defadd19c0abb'
N=16;B0=5
REPO='18032010thanh-stack/jaxstory'
def digest(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def jsonout(p,r):p.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
def jread(p):return json.loads(p.read_text())
def cmd(*v,timeout=240):
 return subprocess.run([str(x)for x in v],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,check=True,timeout=timeout).stdout
def patch_worker(stock,fragment):
 hook='for a,b in groups:\n'
 assert stock.count(hook)==1 and fragment.count('bpy.ops.render.render(animation=True)')==1
 old_expected=[
  'r.image_settings.file_format="PNG"',
  'r.image_settings.color_mode="RGB"',
  'r.image_settings.color_depth="8"',
  'r.image_settings.compression=60',
  'bpy.ops.render.render(write_still=True)']
 assert all(stock.count(h)==1 for h in old_expected)
 pre=stock.split(hook,1)[0]
 assert 'bpy.ops.render.render(' not in pre
 return pre+fragment
def validate_pair(fixture,renders):
 for x in renders:
  assert len(x['index'])==N and [r['n']for r in x['index']]==list(range(N))
  assert [r['f']for r in x['index']]==list(range(B0,B0+N))
  assert x['clock_verified']=={'size':[96,160],'frames':N,'fps':'30/1'}
 rgb_good=all(renders[0]['ordered_rgb_sha256']==r['ordered_rgb_sha256'] for r in renders[1:])
 bytes_good=all(renders[0]['ordered_png_sha256']==r['ordered_png_sha256'] for r in renders[1:])
 clock_good=all(renders[0]['decoded_picture_sha256']==r['decoded_picture_sha256'] for r in renders[1:])
 ds=[(renders[i]['render_wall_seconds']-renders[j]['render_wall_seconds'])/renders[i]['render_wall_seconds'] for i,j in ((0,1),(3,2))]
 med=statistics.median(ds)
 winner=bool(rgb_good and clock_good and med>=.20 and min(ds)>=.15 and all(
    renders[b]['median_rendered_frame_delta_seconds'] <= renders[a]['median_rendered_frame_delta_seconds']
    for a,b in ((0,1),(3,2))))
 return dict(decoded_RGB_exact_all_sixteen_across_all_modes=rgb_good,png_file_bytes_exact_all=bytes_good,
   decoded_mp4_clock_and_picture_exact=clock_good,paired_wall_reduction_AB_BA=ds,median_wall_reduction=med,
   status='PROMISING_FIXTURE_ONLY_REQUIRES_REPRESENTATIVE_GITHUB_TEST' if winner else 'KEEP_EXISTING_STILL_OPERATOR',
   next_action='No production change or carry; Root may consider a separately authorized representative whole-scene RGB parity benchmark.' if winner else 'Stop. Do not change the existing renderer or schedule another A/B solely on this result.')
def main():
 root=Path(sys.argv[1]).resolve();root.mkdir(mode=0o700)
 assert os.environ.get('GITHUB_ACTIONS')=='true' and os.environ.get('GITHUB_REPOSITORY')==REPO and os.environ.get('GITHUB_JOB')=='synthetic-operator-ab'
 assert re.fullmatch(r'[0-9a-f]{40}',os.environ['GITHUB_SHA']) and os.environ['RUNNER_OS']=='Linux'
 w=SYS/'blender_worker.py'; assert digest(w)==WORKER_LOCK and digest(SYS/'v1.py')==V1_LOCK
 private=root/'private'; private.mkdir(mode=0o700)
 job=private/'immutable-fixture';job.mkdir()
 out=root/'public-safe';out.mkdir()
 build0=time.monotonic()
 src=private/'synthetic-only-60fps.mp4'
 cmd('ffmpeg','-v','error','-f','lavfi','-i','testsrc2=size=96x160:rate=60','-frames:v',N*2,'-c:v','libx264','-threads','1','-pix_fmt','yuv420p',src)
 cmd(sys.executable,SYS/'v1.py','source',src,job/'source-clock.json')
 clock=jread(job/'source-clock.json')
 assert clock['output_to_source_ordinal']==list(range(0,N*2,2)) and clock['output_fps']=='30/1'
 cmd('blender','--disable-autoexec','-b','-t','2','--python-exit-code','1','--python',HERE/'ab_synthetic_fixture.py','--',job/'fixture.blend')
 synth={'schema':1,'episode':'synthetic','scene':'operator-ab','attempt':'one-gh-standard-lane',
  'backend':'fixture-cpu','synthetic_fixture':True,'source_clock':'source-clock.json','native_blend':'fixture.blend','dependencies':[],
  'output_ordinals':[0,N-1],'blender_first_frame':B0,'resolution':[96,160],'engine':'CYCLES'}
 jsonout(job/'spec.json',synth)
 frozen=json.loads(cmd(sys.executable,SYS/'v1.py','init',job));jh=digest(job/'job.json')
 assert frozen['job_sha256']==jh and v1.load_job(job,verify_tools=True)['spec']==synth
 patch=private/'fixture-only-animation-worker.py'
 patch.write_text(patch_worker(w.read_text(),(HERE/'animation_group_fragment.py').read_text()))
 compile(patch.read_text(),str(patch),'exec')
 prep=round(time.monotonic()-build0,3)
 npath=job/'fixture.blend';nh=digest(npath)
 mode_order=('still','animation','animation','still')
 metrics=[]
 for k,mode in enumerate(mode_order,1):
  stage=private/f'pass-{k:02d}-{mode}';stage.mkdir()
  script=w if mode=='still' else patch
  start=time.monotonic();trace=[]
  with (private/f'pass-{k:02d}-blender.log').open('w')as l:
   proc=subprocess.Popen(['blender','--disable-autoexec','-b',str(npath),'-t','2','--python-exit-code','1','--python',str(script),'--',str(job/'job.json'),str(stage),json.dumps([[0,N-1]])],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
   assert proc.stdout is not None
   for line in proc.stdout:
    l.write(line)
    if line.startswith('V1_ACTUAL_FRAME '):
     _,a,b,size=line.split()
     trace.append({'n':int(a),'f':int(b),'bytes':int(size),'post_write_elapsed_seconds':round(time.monotonic()-start,6)})
   code=proc.wait(timeout=20)
  duration=round(time.monotonic()-start,6)
  if code or len(trace)!=N:
   lines=(private/f'pass-{k:02d}-blender.log').read_text()[-2400:]
   jsonout(out/'ab-result.json',{'status':'STOP_NO_PARITY_OR_PERFORMANCE_CLAIM','synthetic_only':True,'failed_operator':mode,'exit':code,'actual_portable_frame_count':len(trace),'tail':lines})
   print('A/B fixture stopped; actual Blender writer or numbering differs: read diagnostic artifact. No production change.')
   return
  assert digest(npath)==nh and digest(job/'job.json')==jh
  v1.load_job(job,verify_tools=True)
  group=stage/f"{0:08d}-{N-1:08d}"
  assert {f.name for f in group.iterdir()}=={f"render_{n:08d}.png"for n in range(N)}
  t0=time.monotonic()
  v1.receipt_call('record',job,group,0,N-1);v1.receipt_call('verify',job,group,0,N-1)
  rc=jread(group/'receipt.json')
  assert rc['lock_sha256']==jh and rc['recorded_count']==N and set(rc['frames'])==set(str(n)for n in range(N))
  rows=[rc['frames'][str(n)]for n in range(N)]
  for i,q in enumerate(rows):
   assert q['bytes']==trace[i]['bytes'] and q['file_sha256']==digest(group/q['file']) and [q['width'],q['height']]==[96,160]
  ticks=round(time.monotonic()-t0,6)
  vid=private/f'pass-{k:02d}.mp4';t1=time.monotonic()
  with (private/f'pass-{k:02d}-encode.log').open('wb')as l:v1.encode_picture([group/x['file']for x in rows],vid,l)
  inspected=v1.probe_video(vid);assert inspected=={'size':[96,160],'frames':N,'fps':'30/1'}
  dh=v1.decoded_hash(vid)
  encoding=round(time.monotonic()-t1,6)
  intervals=[y['post_write_elapsed_seconds']-x['post_write_elapsed_seconds']for x,y in zip(trace,trace[1:])]
  record={'mode':mode,'position':k,'render_wall_seconds':duration,'launch_to_first_actual_write_seconds':trace[0]['post_write_elapsed_seconds'],
    'median_rendered_frame_delta_seconds':statistics.median(intervals),'official_raw_record_and_RGB_readback_seconds':ticks,
    'ordinary_mute_h264_encode_and_clock_readback_seconds':encoding,'clock_verified':inspected,'run_index':trace,
    'ordered_rgb_sha256':[x['decoded_rgb_sha256']for x in rows],'ordered_png_sha256':[x['file_sha256']for x in rows],
    'decoded_picture_sha256':dh,'receipt_sha256':digest(group/'receipt.json'),'shared_fixture_job_sha256':jh}
  receipt_name=f'official-fixture-{k:02d}-{mode}-receipt.json'
  shutil.copyfile(group/'receipt.json',out/receipt_name)
  metrics.append({**record,'index':trace,'fixture_receipt_file':receipt_name})
  print(f'Actual {mode} pass {k}: {N} native 5–20 PNGs, render {duration}s, official receipt {ticks}s, encode/clock {encoding}s',flush=True)
 proof={'schema':1,'scope':'ARTIFICIAL_PUBLIC_PRIMITIVES_GITHUB_FIXTURE_ONLY','run_id':int(os.environ['GITHUB_RUN_ID']),'run_attempt':int(os.environ['GITHUB_RUN_ATTEMPT']),'workflow_commit':os.environ['GITHUB_SHA'],
 'same_process_count_per_arm':1,'standard_lanes':1,'production_frames':0,'source_to_output_orders':clock['output_to_source_ordinal'],
 'source_60fps_sha256':clock['source_sha256'],'fixture_prep_seconds':prep,'native_unchanged_sha256':nh,
 'official_worker_sha256':WORKER_LOCK,'pinned_v1_sha256':V1_LOCK,'fixture_private_animation_worker_sha256':digest(patch),
 'per_pass':metrics,'result':validate_pair(job,metrics)}
 jsonout(out/'ab-result.json',proof)
 assert {p.name for p in out.iterdir()}=={'ab-result.json',*(r['fixture_receipt_file']for r in metrics)}
 print(json.dumps({'fixture_result':proof['result'],'public_output':'numeric and exact fixture receipts only'}),flush=True)
if __name__=='__main__':main()
