"""Current provisional exact S08-D source replay from verified published H
outgoing native pose and canonical local authorized MISC/hair.
No protected original/reference imagery is embedded in source."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,os,shutil,subprocess,sys,tempfile
from PIL import Image
HERE=Path(__file__).resolve().parent;NATIVE=range(2551,2759);SMOKE=[2559,2618,2661,2704,2725]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def module(n,p):
 spec=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def verify(p):
 j=json.loads((p/'MANIFEST.json').read_text())
 for x in j['files']:
  r=Path(x['path']);assert not r.is_absolute() and '..' not in r.parts;f=p/r
  assert not f.is_symlink()and f.stat().st_size==x['bytes']and sha(f)==x['sha256'],r
def copyfiles(source,manifest,target):
 for x in manifest['files']:
  p=source/x['path'];assert not p.is_symlink() and p.stat().st_size==x['bytes'] and sha(p)==x['sha256']
  q=target/x['path'];assert not q.exists();q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,q)
def run(blender,script,args,env,load=None):
 cmd=[blender,'-b','--disable-autoexec','-t','1']+([str(load)]if load else ['--factory-startup'])
 subprocess.run(cmd+['--python-exit-code','11','-P',str(script),'--',*map(str,args)],env=env,check=True)
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for k in ('base','s05','s07','repo','out'):p.add_argument('--'+k,type=Path,required=True)
 p.add_argument('--blender',default='blender');p.add_argument('--frames',nargs='+',type=int);p.add_argument('--smoke',action='store_true');p.add_argument('--metadata-only',action='store_true')
 a=p.parse_args();base,s05,s07,repo,out=(getattr(a,k).resolve()for k in ('base','s05','s07','repo','out'));assert all(not out.is_relative_to(x)for x in (base,s05,s07,HERE));req=json.loads((HERE/'BASE_REQUIREMENTS.json').read_text())
 assert sha(base/'MANIFEST.json')==req['base_manifest_sha256'] and sha(s07/'MANIFEST.json')==req['s07_manifest_sha256'] and sha(s07/'TRANSPORT.json')==req['s07_transport_sha256']
 assert sha(s05/'MANIFEST.json')==req['s05_caption_font_manifest_sha256']
 verify(base);verify(s05);verify(s07)
 if (HERE/'MANIFEST.json').exists():verify(HERE)
 m=module('slipper_base',base/'render_scene.py');m.check_repo(repo);out.mkdir(exist_ok=True,parents=True)
 frames=[]if a.metadata_only else sorted(set(a.frames or (SMOKE if a.smoke else NATIVE)));assert all(f in NATIVE for f in frames)
 with tempfile.TemporaryDirectory(prefix='slipper_S08_local_',dir=out.parent)as tmp:
  W=Path(tmp);work=W/'merged';work.mkdir()
  copyfiles(s07/'payload',json.loads((s07/'PAYLOAD_MANIFEST.json').read_text()),work)
  copyfiles(HERE/'payload',json.loads((HERE/'PAYLOAD_MANIFEST.json').read_text()),work)
  sig=work/'render/cast-pack-E/cast_signature.json';sig.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(base/'render/cast-pack-E/cast_signature.json',sig)
  font=work/'assets/special/fonts/DejaVuSans-Bold.ttf';font.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(s05/'payload/assets/special/fonts/DejaVuSans-Bold.ttf',font)
  assert sha(work/'locked/SCENE07_APPROVAL.json')==req['s07_portable_lock_sha256']
  lock=json.loads((work/'locked/SCENE07_APPROVAL.json').read_text());assert lock['status']=='INDEPENDENT_PROVISIONAL_SCENE_PICTURE_PHYSICS_PASS' and not lock['owner_approved']
  assert sha(work/lock['outgoing_state'])==req['s07_outgoing_state_sha256']
  assert sha(work/'scene08_return_draft.py')==req['source_code_original_and_portable_sha256'] and sha(work/'audit/S08_locked_stage_fast_adapter.py')==req['portable_adapter_sha256']
  proof=s07/'proof/H_OUTGOING_F2520_RUNTIME.json';assert sha(proof)==req['s07_outgoing_runtime_proof_sha256'];pr=json.loads(proof.read_text())
  shutil.copy2(proof,work/'audit/H_OUTGOING_F2520_RUNTIME.json')
  # Restore ONLY required predecessor native pose while validating every
  # archived member; no duplicate large prior source-stage render tree.
  store=W/'restore'
  subprocess.run([sys.executable,str(s07/'scripts/restore_selected_pose.py'),'--group','scene07','--member','native/S07_F2520_reopen.blend','--output',str(store)],check=True)
  prior=store/'native/S07_F2520_reopen.blend';assert sha(prior)==pr['public_sanitized_raw_sha256']
  misc=work/'Misc';m.expand_misc(repo,misc);md=next(misc.rglob('textures/Misc'))
  env=os.environ.copy()
  for k in tuple(env):
   if k.startswith('SL')and(k.endswith('_OUT')or k in ('SL_WIDTH','SL10_CAM')):env.pop(k)
  env.update(JAX_STORYTIME_REPO=str(repo),S08_FAST_PACKED='1',SL_WIDTH='432',S07_PROVISIONAL_ORIGINAL='1',OMP_NUM_THREADS='1',SLIPPER_CURRENT_OUTPUT=str(out/'S08'))
  runtime=W/'H_outgoing_local_authorized.blend';proof_png=W/'prior_visual_check.png'
  run(a.blender,s07/'scripts/relink_project_misc_hair.py',['--repo',repo,'--misc-dir',md,'--studio-light',work/'lighting/S07_balanced_daylight.sl','--output',runtime,'--render',proof_png],env,load=prior)
  rgb=hashlib.sha256(Image.open(proof_png).convert('RGB').tobytes()).hexdigest();assert rgb==pr['accepted_H_F2520_RGB_sha256']==pr['accepted_H_F2550_RGB_sha256']
  (out/'verified_prior_current_H_stage.json').write_text(json.dumps({'prior_F2520_F2550_RGB_exact':True,'original_H_pose_sha256':pr['original_retained_G_packed_sha256'],'public_sanitized_raw_sha256':sha(prior),'local_rehydrated_RGB_sha256':rgb,'owner_approved':False,'asset_mode':'PROVISIONAL_ORIGINAL_ONLY'},indent=2)+'\n')
  prior.unlink() # disposable checksum-verified restored copy, original transport unchanged
  env.update(SLIPPER_S07_OUTGOING_RUNTIME=str(runtime),SLIPPER_S07_OUTGOING_RUNTIME_SHA256=sha(runtime),SLIPPER_S07_OUTGOING_RUNTIME_RGB_SHA256=rgb)
  mode='metadata'if a.metadata_only else ('smoke'if frames!=list(NATIVE)else'full')
  run(a.blender,work/'audit/scene08_portable_replay.py',[mode,*frames],env)
  if not a.metadata_only:
   cap=module('caption',work/'caption_s08_d.py');movie=out/'S08_D_current_provisional_silent_replay.mp4'if frames==list(NATIVE)else None
   got=cap.caption(out/'S08',out/'S08_captioned',movie);assert got==frames
if __name__=='__main__':main()
