"""Render actual authored scene V1.1 visual evidence on GitHub only. Not a formal stage lock or final-approved output."""
import bpy,sys,json,time,os,hashlib
from pathlib import Path
p=Path(sys.argv[sys.argv.index('--')+1]).resolve();frames=[int(x) for x in sys.argv[sys.argv.index('--')+2:]]
assert os.environ.get('GITHUB_ACTIONS')=='true' and os.environ['GITHUB_REPOSITORY']=='18032010thanh-stack/jaxstory'
p.mkdir(parents=True,exist_ok=True); s=bpy.context.scene;r=s.render
assert [r.resolution_x,r.resolution_y]==[1080,1920] and r.resolution_percentage==100 and r.fps==30 and r.fps_base==1 and s.camera
r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='8';r.image_settings.compression=40;r.use_file_extension=True
rows=[]
for n in frames:
 f=s.frame_start+n;assert s.frame_start<=f<=s.frame_end;s.frame_set(f);r.filepath=str(p/f'frame_{n:05d}.png');t=time.monotonic();bpy.ops.render.render(write_still=True);out=Path(r.filepath);assert out.exists();rows.append({'ordinal':n,'native_frame':f,'file':out.name,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'seconds':round(time.monotonic()-t,3)});print('ACTUAL_SCENE_WITNESS',n,rows[-1]['seconds'],flush=True)
(p/'witness_receipt.json').write_text(json.dumps({'kind':'actual_native_V1.1_visual_witness_pending_formal_lock','resolution':[1080,1920],'fps':30,'renderer':bpy.app.version_string,'native_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'workflow_sha':os.environ['GITHUB_SHA'],'run_id':os.environ['GITHUB_RUN_ID'],'runner':os.environ['RUNNER_NAME'],'frames':rows},indent=2))
