"""Read-only approved V1.1 source, save a raster-only preview copy. Never render."""
import bpy,json,sys,hashlib,os
from pathlib import Path
P=Path(sys.argv[sys.argv.index('--')+1]).resolve()
N='Strength_S01_R14_PHONE_QA_ONLY.blend'
B='Strength_V11_WORKING.blend'
PART='preview-raster-contract.json'
S=bpy.context.scene
assert Path(bpy.data.filepath).resolve()==P/B and S.render.resolution_percentage==100
assert (S.frame_start,S.frame_end)==(1,149) and list(S['exact_existing_source_output_ordinal_range'])==[0,148]
R=S.render
assert (R.resolution_x,R.resolution_y,R.fps,R.fps_base,R.engine)==(1080,1920,30,1.,'CYCLES')
assert not (P/N).exists() and not (P/PART).exists()
def digest(p):
    with p.open('rb') as a:return hashlib.file_digest(a,'sha256').hexdigest()
old=digest(P/B)
R.resolution_x=432;R.resolution_y=768
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(P/N),copy=True,compress=True)
assert digest(P/B)==old
(P/PART).write_text(json.dumps({'schema':1,'purpose':'ep01_s01_r14_phone_mute_motion_only','scope':[0,148],
  'preview_only':True,'eligible_for_stage_lock':False,'no_1080_carry_or_mux_as_final':True,
  'note':'Exact already-authorized native shape, temporarily raster-only copy. No changes to camera, timing, aspect, lighting, actor or dependencies.',
  'source_native_name':B,'source_1080_native_sha256':old,'preview_native':N,'preview_native_sha256':digest(P/N),
  'resolutions':{'source':[1080,1920],'preview':[432,768]},'fps':'30/1','engine':'CYCLES',
  'provider_environment_candidate':os.environ.get('GITHUB_ACTIONS')=='true'},indent=2)+'\n')
