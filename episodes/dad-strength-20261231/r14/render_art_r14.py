import bpy as b,os,json,hashlib,time
from pathlib import Path
S=b.context.scene;S.render.resolution_percentage=int(os.getenv('DAD_R14_PERCENT','30'));S.render.threads=2;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.compression=4;S.render.engine='CYCLES';S.cycles.samples=int(os.getenv('DAD_R14_SAMPLES','6'));S.cycles.use_denoising=os.getenv('DAD_R14_DENOISE','0')=='1';D=Path(os.environ.get('DAD_R14_OUTPUT','out/art-probe')).resolve();D.mkdir(exist_ok=True,parents=True)
# Every ordinal file written by Blender; no resampling source imagery.
for g in map(int,os.environ.get('DAD_R14_FRAMES','24,74,130,192,260,321,409,462,561,752,883,1024,1251,1430,1505,1648,1742,1898,2060,2140,2370,2492,2633,2750,2834').split(',')):
 if (D/f'{g:05}.png').exists():continue
 t=time.monotonic();S.frame_set(g+1);S.render.filepath=str(D/f'{g:05}.png');b.ops.render.render(write_still=True);r={'ordinal':g,'seconds':time.monotonic()-t,'sha256':hashlib.sha256(Path(S.render.filepath).read_bytes()).hexdigest(),'width':int(S.render.resolution_x*S.render.resolution_percentage/100),'height':int(S.render.resolution_y*S.render.resolution_percentage/100),'samples':S.cycles.samples,'engine':S.render.engine}
 with (D/'render.jsonl').open('a') as x:x.write(json.dumps(r)+'\n')
 print('ART-FRAME',r,flush=True)

