"""Render existing native frame times; accept no source footage or pre-rendered frames."""
import bpy as b, json,os,sys,time,hashlib
from pathlib import Path
s=b.context.scene
task=json.loads(os.environ['EP_TASK']);out=Path(os.environ['RUNNER_TEMP'])/'parking'/'render';out.mkdir(exist_ok=True)
s.render.threads_mode='FIXED';s.render.threads=int(os.environ.get('JAX_THREADS','4'));s.render.use_persistent_data=True
s.cycles.samples=int(task.get('spp',os.environ.get('JAX_SPP',4)));s.cycles.use_denoising=True;s.cycles.use_adaptive_sampling=False
s.render.resolution_x=int(task['w']);s.render.resolution_y=int(task['w'])*16//9;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=15
s.render.filepath=str(out/'f_');mode=task['mode']
nums=([20,761,1505,1869,1874,1878,1957,2079,2425,2615] if mode=='canary' else sorted(set([1]+list(range(max(1,task['lo']-1),task['hi']+1)))))
results=[];begin=time.perf_counter();last=[begin]
def ledger(ss):
 f=ss.frame_current;p=out/f'f_{f:05d}.png';assert p.exists() and p.stat().st_size>100
 results.append([f,p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest(),round(time.perf_counter()-last[0],3),ss.camera.name]);last[0]=time.perf_counter()
 (out/'receipts.json').write_text(json.dumps({'renderer':'Blender '+b.app.version_string+' Cycles CPU/OIDN','version':task['v'],'base':'80a4d152e7f34c38513b5b0d8279552b41dc468f','commit':os.environ.get('GITHUB_SHA'),'run':os.environ.get('GITHUB_RUN_ID'),'size':[ss.render.resolution_x,ss.render.resolution_y],'spp':ss.cycles.samples,'mode':mode,'ordinals_1_based':results,'seconds':time.perf_counter()-begin},separators=(',',':')))
 print('done animation-frame',f,flush=True)
if mode=='canary':
 for f in nums:
  s.frame_set(f);s.render.filepath=str(out/f'f_{f:05d}.png');b.ops.render.render(write_still=True);ledger(s)
else:
 if task['lo']>2:
  s.frame_set(1);s.render.filepath=str(out/'f_00001.png');b.ops.render.render(write_still=True);ledger(s)
 s.render.filepath=str(out/'f_#####');s.frame_start=max(1,task['lo']-1);s.frame_end=task['hi'];s.frame_step=1
 b.app.handlers.render_write.append(ledger);b.ops.render.render(animation=True);b.app.handlers.render_write.remove(ledger)
 assert {r[0] for r in results}==set(nums)
