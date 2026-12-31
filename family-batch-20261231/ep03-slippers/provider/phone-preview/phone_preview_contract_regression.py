"""Offline contract regression only. No renderer, fake provider, stage or preview.
Tests the exact pinned stock transform and pure resolution/role scope and CLI denial.
"""
from pathlib import Path
import sys,tempfile,subprocess,json,importlib.util,hashlib,copy
here=Path(__file__).resolve().parent
base=Path(sys.argv[1]).resolve();stock=base/'v1.py';clock={'source_sha256':'26bebd0499d2760067a26cdc307b5ca82acd3618005fcf679bd1ed36ecd2754e','schema':1,'output_to_source_ordinal':list(range(1181)),'output_fps':'30/1'}
spec={'schema':1,'episode':'ep03-slippers','scene':'s01','stage':'V1.1','workflow':'stylized_stages','attempt':'actual-qa-preview','backend':'github-actions-ubuntu-24-cycles-cpu-blender-4.3.2','execution_policy':'github_actions_only','native_blend':'native.blend','engine':'CYCLES','blender_first_frame':0,'preview_only':True,'production_trial_kind':'ep03_s01_phone_mute_motion_only','resolution':[432,768],'output_ordinals':[0,163]}
tests={}
with tempfile.TemporaryDirectory(prefix='ep03-phone-only-regression-')as temp:
 t=Path(temp);fork=t/'v1.py'
 subprocess.run([sys.executable,str(here/'install_exact_phone_preview_fork.py'),str(stock),'--test-emit',str(fork)],check=True,stdout=subprocess.PIPE)
 for f in base.glob('*.py'):
  if f.name!='v1.py':(t/f.name).symlink_to(f)
 sys.path.insert(0,str(t))
 sp=importlib.util.spec_from_file_location('preview_offline_candidate_only',fork);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
 assert m.profile(spec,clock)==(0,163);tests['exact_only_real_preview_source_scope']=True
 n={**spec,'scene':'neutral-donor-only','backend':'github-actions-neutral-identity-only','resolution':[1080,1920],'output_ordinals':[0,0]}
 assert m.profile(n,clock)==(0,0);tests['exact_original_neutral_numeric_profile']=True
 for k,v in [('scene','s02'),('episode','ep04-toys'),('resolution',[1080,1920]),('output_ordinals',[0,162]),('engine','BLENDER_WORKBENCH'),('preview_only',False),('synthetic_fixture',True),('production_trial_kind','other'),('blender_first_frame',1)]:
  b={**spec,k:v}
  try:m.profile(b,clock)
  except ValueError:tests['reject_wrong_'+k]=True
  else:raise RuntimeError('bad scope accepted '+k)
 try:m.profile(spec,{**clock,'source_sha256':'f'*64})
 except ValueError:tests['wrong_source_rejected']=True
 else:raise RuntimeError('wrong source accepted')
 j=t/'job';j.mkdir();(j/'spec.json').write_text(json.dumps(spec))
 forbidden=[['style-lock-v11',str(j),str(t/'review'),str(t/'out')],['style-review-v12',str(j),str(t/'review'),str(t/'out')],['carry-plan',str(j),str(j)],['picture',str(j),str(t/'out')],['compose',str(t/'x'),str(t/'out'),str(j)]]
 for q in forbidden:
  r=subprocess.run([sys.executable,str(fork),*q],capture_output=True,text=True)
  assert r.returncode!=0 and 'cannot lock/review stage' in r.stderr,(q,r.stderr);tests['cli_denies_'+q[0]]=True
 (j/'spec.json').write_text(json.dumps(n));r=subprocess.run([sys.executable,str(fork),'render',str(j)],capture_output=True,text=True)
 assert r.returncode!=0 and 'neutral donor is numeric-only' in r.stderr;tests['neutral_never_renderable']=True
 print(json.dumps({'status':'offline pure preview-only profile and CLI deny tests; no actual provider/render','fork_sha256':hashlib.sha256(fork.read_bytes()).hexdigest(),'count':len(tests),'tests':tests},indent=2))
