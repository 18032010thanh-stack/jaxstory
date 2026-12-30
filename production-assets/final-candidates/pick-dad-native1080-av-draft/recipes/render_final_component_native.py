"""Use only after approved actual full native visual plan. Run Blender
-b exact immutable packed source --disable-autoexec --python this -- plan.json component output_folder.
True native render from original camera/rig at exact sampled source PTS,
not upscale. Existing scene fps60 unchanged to evaluate source animation properly.
"""
import bpy as b,sys,json,hashlib
from pathlib import Path
S=b.context.scene;args=sys.argv[sys.argv.index('--')+1:];plan=json.load(open(args[0]));q=next(j for j in plan['actual_component_jobs']if j['component']==args[1]);assert q['packed_sha256'];assert hashlib.file_digest(open(b.data.filepath,'rb'),'sha256').hexdigest()==q['packed_sha256'];D=Path(args[2]);D.mkdir(parents=True,exist_ok=True);requested=set(int(v)for v in args[3].split(',')) if len(args)>3 and args[3] else {f['output_f']for f in q['frame_map']};marker=Path(args[4])if len(args)>4 else D/'completed_attempt.txt'
assert not [o.name for o in b.data.objects if o.library];assert not [im.name for im in b.data.images if im.users and im.source=='FILE'and not im.packed_file]
assert S.render.fps==60,'retain source native animation clock'
photo=q['component']=='S04_forest_photo';S.render.resolution_x=1000 if photo else 1080;S.render.resolution_y=1460 if photo else 1920;S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.image_settings.compression=60
for f in q['frame_map']:
 if f['output_f'] not in requested:continue
 S.frame_set(f['blender_local_f']);b.context.view_layer.update();S.render.filepath=str(D/f"final_{f['output_f']:04d}.png");b.ops.render.render(write_still=True)
 out=Path(S.render.filepath);assert out.is_file() and out.stat().st_size>1000
 with marker.open('a')as m:m.write(str(f['output_f'])+'\n');m.flush()
