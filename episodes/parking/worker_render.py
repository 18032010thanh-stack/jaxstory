"""Render existing native frame times; accept no source footage or pre-rendered frames."""
import bpy as b, json,os,sys,time,hashlib
from pathlib import Path
s=b.context.scene
task=json.loads(os.environ['EP_TASK']);out=Path(os.environ['RUNNER_TEMP'])/'parking'/'render';out.mkdir(exist_ok=True)
s.render.threads_mode='FIXED';s.render.threads=int(os.environ.get('JAX_THREADS','4'));s.render.use_persistent_data=True
s.cycles.samples=int(os.environ.get('JAX_SPP',6));s.cycles.use_denoising=True;s.cycles.use_adaptive_sampling=False
s.render.resolution_x=int(task['w']);s.render.resolution_y=int(task['w'])*16//9;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=15
s.render.filepath=str(out/'f_');mode=task['mode']
nums=([20,761,1505,1869,1874,1878,1957,2079,2425,2615] if mode=='canary' else sorted(set([1]+list(range(max(1,task['lo']-1),task['hi']+1)))))
results=[];begin=time.perf_counter()
for f in nums:
 t=time.perf_counter();s.frame_set(f);p=out/f'f_{f:05d}.png';s.render.filepath=str(p);b.ops.render.render(write_still=True)
 results.append([f,p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest(),round(time.perf_counter()-t,3),s.camera.name])
 (out/'receipts.json').write_text(json.dumps({'renderer':'Blender '+b.app.version_string+' Cycles CPU/OIDN','version':task['v'],'base':'80a4d152e7f34c38513b5b0d8279552b41dc468f','commit':os.environ.get('GITHUB_SHA'),'run':os.environ.get('GITHUB_RUN_ID'),'size':[s.render.resolution_x,s.render.resolution_y],'spp':s.cycles.samples,'mode':mode,'ordinals_1_based':results,'seconds':time.perf_counter()-begin},separators=(',',':')))
 print('done animation-frame',f,flush=True)
