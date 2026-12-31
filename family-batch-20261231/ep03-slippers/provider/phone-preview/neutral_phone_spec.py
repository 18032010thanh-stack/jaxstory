"""Collect-only genuine neutral donor identity; never an approval/production init."""
from pathlib import Path
import sys,json,shutil
p,clock=map(Path,sys.argv[1:]);shutil.copyfile(clock,p/'source-clock.json')
d=json.loads((p/'private-texture-dependencies.json').read_text())['files']
spec={'schema':1,'workflow':'stylized_stages','stage':'V1.1','episode':'ep03-slippers','scene':'neutral-donor-only','attempt':'a3-r28-phone-neutral','preview_only':True,'production_trial_kind':'ep03_s01_phone_mute_motion_only','backend':'github-actions-neutral-identity-only','source_clock':'source-clock.json','native_blend':'native.blend','inventory':'inventory.json','dependencies':['inventory.json','source-clock.json',*d], 'output_ordinals':[0,0],'blender_first_frame':0,'resolution':[1080,1920], 'engine':'CYCLES','execution_policy':'github_actions_only'}
(p/'spec.json').write_text(json.dumps(spec,indent=2)+'\n')
