"""Run on clean native, fair groups of eight actual motion frames. No interpolation."""
import bpy as b,os,time,fcntl,hashlib,json
from pathlib import Path
s=b.context.scene;eng=os.environ.get('EP_ENGINE','BLENDER_WORKBENCH');s.render.engine=eng
if eng=='BLENDER_WORKBENCH':s.view_settings.view_transform='Standard'
s.render.resolution_percentage=int(os.getenv('EP_PERCENT','25'));s.cycles.use_denoising=False
s.cycles.samples=int(os.getenv('EP_SAMPLES','2'))
try:s.eevee.taa_render_samples=int(os.getenv('EP_SAMPLES','2'))
except:pass
O=Path(os.environ['EP_OUTPUT']);O.mkdir(exist_ok=True,parents=True)
start=int(os.getenv('EP_START',str(s.frame_start)));stop=int(os.getenv('EP_END',str(s.frame_end)));step=int(os.getenv('EP_STEP','4'))
fs=list(range(start,stop+1,step));raw=[];b.context.preferences.filepaths.save_version=0
lockpath=os.getenv('EP_LOCK','/workspace/shared/jax-blender-heavy.lock'); lock=open(lockpath,'a') if lockpath!='none' else None
for k in range(0,len(fs),8):
 t=time.monotonic()
 if lock:fcntl.flock(lock,fcntl.LOCK_EX)
 wait=time.monotonic()-t
 try:
  for j,f in enumerate(fs[k:k+8],k):
   dest=O/f'{j:05d}.png';s.frame_set(f);s.render.filepath=str(dest);t=time.monotonic()
   if not dest.exists():b.ops.render.render(write_still=True)
   buf=dest.read_bytes();raw.append({'ordinal':f-1,'output':dest.name,'seconds':round(time.monotonic()-t,3),'wait_group':round(wait,3) if j==k else 0,'bytes':len(buf),'sha256':hashlib.sha256(buf).hexdigest()})
  (O/'hashes.json').write_text(json.dumps(raw,indent=1))
 finally:
  if lock:fcntl.flock(lock,fcntl.LOCK_UN)
 if lock:time.sleep(.3)
print('TRUE_FRAME_RECEIPT',len(raw),eng,s.render.resolution_percentage,fs[:1],fs[-1:])
