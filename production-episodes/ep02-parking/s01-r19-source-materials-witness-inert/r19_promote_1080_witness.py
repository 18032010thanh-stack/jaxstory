"""Fresh Blender native raster sizing only. No old pixels, no render or stage."""
import bpy as b,sys,json,hashlib
from pathlib import Path
S=b.context.scene;P=Path(b.data.filepath).resolve();dst,author,report=map(lambda p:Path(p).resolve(),sys.argv[sys.argv.index('--')+1:])
H=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
A=json.loads(author.read_text())
assert P.name=='Parking_R19_Source_Materials_Witness.blend' and A['actual_new_R19_native_sha256']==H(P)
assert dst.name=='Parking_R19_Stock1080_Witness.blend' and dst.parent==P.parent and not dst.exists() and not report.exists()
assert (S.frame_start,S.frame_end,S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage,S.render.fps,S.render.fps_base)==(1,147,432,768,100,30,1.0)
assert S.render.engine=='CYCLES' and S.cycles.samples==5 and S.cycles.use_denoising and S.cycles.device=='CPU' and S.view_settings.view_transform=='Standard'
assert A['whole147_actor_prop_camera_and_local_driver_light_state_exact'] and A['only_actual_material_world_and_two_source_sun_values_changed']
# Same native camera sensor aspect, lighting, materials, rig, action and time;
# old phone preview pixels are never used. Fresh production raster will be 1080.
S.render.resolution_x=1080;S.render.resolution_y=1920
assert S.render.resolution_percentage==100 and abs(1080/1920-432/768)<1e-9
S.frame_set(1);b.context.view_layer.update();b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=False)
dst.with_suffix('.native.json').write_bytes(P.with_suffix('.native.json').read_bytes())
Q={'schema':1,'actual_phone_authored_native_sha256':H(P),'actual_targeted_authoring_proof_sha256':H(author),'new_actual_stock1080_native_sha256':H(dst),
'resolution':[1080,1920],'source_fps':'30/1','blender_frame_range':[1,147],'native_color_style_only_prior_authored':True,'pixels_never_carried_from_phone':True,'stock_source_candidate_not_stage':True}
report.write_text(json.dumps(Q,indent=2)+'\n')
print('Actual same authored source native 1080 raster configuration, no old picture or render.')
