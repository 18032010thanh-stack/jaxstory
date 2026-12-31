"""Bind real 432 preview and exact independent 1080 neutral specs separately."""
import argparse,hashlib,json
from pathlib import Path
SCOPE='ep01_s01_r14_phone_mute_motion_only'
SOURCE='a9513999bad24335b1f974724e890994ce5ae5c1c7d3d234d8b86d756f27cef2'
N='Strength_S01_R14_PHONE_QA_ONLY.blend'
P='preview-raster-contract.json'
EXTRA=('causal-frame-native.json','causal-subframe-native.json','grounded-gait-probe.json','preview-actual-admission.json')
def r(p):return json.loads(p.read_text())
def h(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def set_scope(file,base,neutral=False):
 x=r(file)
 assert x['episode']=='ep01-strength' and x['stage']=='V1.1' and x['engine']=='CYCLES'
 assert x['blender_first_frame']==1 and x['resolution']==[1080,1920]
 assert x['scene']==('neutral-cast-authoring' if neutral else 's01-home')
 assert x['output_ordinals']==([0,0] if neutral else [0,148])
 assert r(base/x['source_clock'])['source_sha256']==SOURCE
 cfg=r(base/P);assert cfg['source_1080_native_sha256']==h(base/cfg['source_native_name'])
 assert cfg['preview_native_sha256']==h(base/N) and cfg['preview_native']==N
 assert cfg['scope']==[0,148] and cfg['fps']=='30/1' and cfg['purpose']==SCOPE
 assert cfg['preview_only'] is True and cfg['eligible_for_stage_lock'] is False
 alternate={'production_trial_kind':SCOPE,'preview_only':True,'no_final_artifact':True}
 if not neutral:
  # The normal source native supplies exact asset and cinematic inventory.
  assert x['native_blend']==cfg['source_native_name']
  x['native_blend']=N;x['resolution']=[432,768];x['attempt']='r14-source-causal-phone-review-only'
  assert not set([P,*EXTRA]).intersection(x['dependencies'])
  x['dependencies']+=[P,*EXTRA]
 x.update(alternate)
 file.write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('profile',choices=['normal-staging','neutral-staging']);p.add_argument('job',type=Path)
 a=p.parse_args()
 if a.profile=='normal-staging':f=a.job/'spec.json'
 else:f=a.job/'neutral-collection-spec.json'
 set_scope(f,a.job,a.profile.startswith('neutral'))
