"""Retain actual complete numeric HOLD on unexpected final summary-tool failure only."""
import os,sys,hashlib,json
from pathlib import Path
from raster_scope import PURPOSE,SOURCE,N
assert os.getenv('GITHUB_ACTIONS')=='true' and os.getenv('GITHUB_JOB')=='ep01-strength-r17-style'
j=Path(sys.argv[1]).resolve();exit_code=int(sys.argv[2]);assert exit_code!=0
def r(p):return json.loads(p.read_bytes())
def h(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
s=r(j/'spec.json');n=r(j/'native.json');p=r(j/'owner-palette-proof.json');q=r(j/'preview-raster-contract.json');dst=j/'preview-actual-admission.json'
assert s['episode']=='ep01-strength' and s['scene']=='s01-home' and s['output_ordinals']==[0,148] and s['native_blend']==N and s['production_trial_kind']==PURPOSE and s['preview_only'] is True
cur=h(j/N);assert n['native_sha256']==p['actual_native_sha256']==q['preview_native_sha256']==cur and n['frame_range']==[0,148] and set(n['frames'])==set(n['diagnostics'])==set(n['cinematic'])=={str(i)for i in range(149)}
assert not dst.exists(),'never overwrite a real prior PASS/HOLD report'
dst.write_text(json.dumps({'schema':1,'actual_native_sha256':cur,'scope':[0,148],'overall_purpose':PURPOSE,'source_sha256':SOURCE,'preview_only':True,'scene_admission_result':'HOLD_COMPLETE_ACTUAL_NUMERIC_NOT_AUTHORIZED','why':f'Unexpected final numerical summary exit {exit_code}; actual complete source evidence preserved for independent diagnosis; no image or approval','no_images_no_approval':True,'episode_final_or_stage_lock_forbidden':True,'whole_current_frames':149},indent=2)+'\n')
print('Actual complete current native numeric retained; HOLD, no rendering')
