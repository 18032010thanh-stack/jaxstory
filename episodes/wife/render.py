import bpy as b,sys,os,pathlib,json,time
s=b.context.scene;out=pathlib.Path(os.environ['FRAMES']);out.mkdir(parents=True,exist_ok=True)
w,h=map(int,os.environ.get('SIZE','270x480').split('x'));s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;s.cycles.samples=int(os.environ.get('SAMPLES','2'));s.cycles.use_denoising=False;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=32;s.render.use_persistent_data=True;s.render.filepath=str(out)+'/'
if 'FR' in os.environ:
 for i in [int(v) for v in os.environ['FR'].split(',')]:
  s.frame_set(i+1);s.render.filepath=str(out/('%04d.png'%i));b.ops.render.render(write_still=True)
else:
 lo=int(os.environ.get('LO','0'));hi=int(os.environ.get('HI','1392'));s.frame_start=lo+1;s.frame_end=hi+1;s.render.filepath=str(out)+'/';b.ops.render.render(animation=True)
