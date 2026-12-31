import bpy as b,os,time,json,hashlib
from pathlib import Path as P
D=P(os.environ['FIDELITY_D']);S=b.context.scene;S.render.engine='CYCLES';S.cycles.samples=3;S.cycles.use_denoising=True;S.cycles.max_bounces=3;S.cycles.diffuse_bounces=1;S.cycles.glossy_bounces=2;S.cycles.transparent_max_bounces=2;S.render.threads_mode='FIXED';S.render.threads=4;S.render.resolution_x=1080;S.render.resolution_y=1920;S.render.resolution_percentage=20;S.render.use_persistent_data=True
out=D/'A1i-full-scene-15hz';out.mkdir(exist_ok=True);pic=out/'pictures';pic.mkdir(exist_ok=True);rows=[]
for i,f in enumerate(range(1,384,4)):
 path=pic/f'{i:04d}.png'
 if path.exists():raise RuntimeError('No speculative resume; preserve existing sequence')
 S.frame_set(f);b.context.view_layer.update();S.render.filepath=str(path);t=time.monotonic();b.ops.render.render(write_still=True)
 rows.append({'output_index':i,'source_ordinal':f-1,'native_frame_1based':f,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'actual_render_s':round(time.monotonic()-t,3),'camera':S.camera.name});(out/'picture-receipts.json').write_text(json.dumps(rows,indent=1));print('ACTUAL_CONTINUOUS',i,len(range(1,384,4)),f-1,rows[-1]['actual_render_s'],flush=True)

