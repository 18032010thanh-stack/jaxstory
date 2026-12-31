"""Convert exact accepted-source posed native to a 432×768 phone QA-only candidate.
Only resolution values change. Keep Cycles 16 samples, canonical materials/actors, same source camera aspect.
No local rendering; same runner's official collector must verify exact accepted source fixed data.
"""
import bpy as b,sys,json,hashlib
from pathlib import Path
S=b.context.scene;out=Path(sys.argv[-2]);proof=Path(sys.argv[-1]);prior=Path(b.data.filepath)
assert not out.exists()and not proof.exists()and out.parent.resolve()==prior.parent.resolve()
assert (S.frame_start,S.frame_end,S.render.fps,S.render.fps_base)==(0,163,30,1.)
assert (S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage)==(1080,1920,100)
assert S.render.engine=='CYCLES' and S.cycles.samples==16 and S.cycles.use_denoising
old={'resolution':[S.render.resolution_x,S.render.resolution_y],'aspect':[S.render.pixel_aspect_x,S.render.pixel_aspect_y],'percentage':S.render.resolution_percentage,'engine':S.render.engine,'samples':S.cycles.samples,'denoising':S.cycles.use_denoising,'source_camera_markers':[[x.frame,x.camera.name]for x in S.timeline_markers],'frame_range':[S.frame_start,S.frame_end],'fps':S.render.fps}
pre=hashlib.sha256(prior.read_bytes()).hexdigest()
S.render.resolution_x=432;S.render.resolution_y=768
new={**old,'resolution':[S.render.resolution_x,S.render.resolution_y]}
assert old['resolution'][0]*new['resolution'][1]==old['resolution'][1]*new['resolution'][0]
b.context.preferences.filepaths.save_version=0;b.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True,relative_remap=False)
proof.write_text(json.dumps({'status':'actual source native phone-resolution-only preview derivative, no renderer/approval/final carry','source_full1080_native_sha256':pre,'actual_phone_native_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'before':old,'after':new,'only_resolution_changed':True,'preview_only':True,'full_source_out_ordinals':[0,163]},indent=2)+'\n');print('Actual phone-only same-aspect native derivative; no render')
