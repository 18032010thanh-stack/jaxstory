from pathlib import Path
import sys,os,time,json,hashlib
import bpy as b
task=os.environ.get('DAD_TASK','probe');d=Path(os.environ.get('DAD_DIR',str(Path.cwd()))).resolve()
ver=os.getenv('DAD_VER','V1');s=b.context.scene;s.frame_start=1;s.frame_end=2916;s.render.resolution_x=1080;s.render.resolution_y=1920
s.render.threads_mode='FIXED';s.render.threads=int(os.getenv('DAD_THREADS','2'));s.render.use_persistent_data=True;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=0
s.render.resolution_percentage=int(os.getenv('DAD_PERCENT','25'));s.render.engine=os.getenv('DAD_ENGINE','CYCLES');q=int(os.getenv('DAD_SAMPLES','2'))
if s.render.engine=='CYCLES':s.cycles.samples=q;s.cycles.use_denoising=os.getenv('DAD_DENOISE','0')=='1'
if s.render.engine=='CYCLES' and q==1:
 s.cycles.max_bounces=1;s.cycles.diffuse_bounces=0;s.cycles.glossy_bounces=0
if s.render.engine=='CYCLES' and q>1:s.cycles.use_adaptive_sampling=True
if s.render.engine.startswith('BLENDER_EEVEE'):s.eevee.taa_render_samples=q
if s.render.engine=='BLENDER_WORKBENCH':
 s.display.shading.color_type='MATERIAL';s.display.shading.light='STUDIO';s.display.shading.show_shadows=True;s.display.shading.show_cavity=False;s.display.render_aa='FXAA'
if task.startswith('probe'):frames=[i+1 for i in map(int,os.getenv('DAD_FRAMES','22,83,143,212,281,780,1437,1650,1813,2640,2765').split(','))]
else:frames=list(range(int(os.getenv('DAD_START','0'))+1,int(os.getenv('DAD_END','296'))+2))
out=d/'out'/(task+'-'+ver);out.mkdir(exist_ok=True,parents=True);receipt=out/'receipt.jsonl'
for f in frames:
 dest=out/f'{f-1:05d}.png'
 if dest.exists() and dest.stat().st_size>300:continue
 t=time.monotonic();s.frame_set(f);b.context.view_layer.update();s.render.filepath=str(dest);b.ops.render.render(write_still=True)
 row=dict(ordinal=f-1,frame=f,engine=s.render.engine,render_size=[s.render.resolution_x*s.render.resolution_percentage//100,s.render.resolution_y*s.render.resolution_percentage//100],samples=q,seconds=round(time.monotonic()-t,3),size_bytes=dest.stat().st_size,sha256=hashlib.sha256(dest.read_bytes()).hexdigest())
 with receipt.open('a') as fw:fw.write(json.dumps(row)+'\n')
 print('FRAME-REAL',row,flush=True)
