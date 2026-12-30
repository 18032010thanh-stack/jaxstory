#!/usr/bin/env python3
"""Build disposable, checksum-verified Slipper V2 runtime from pinned handover.
No source-reference frames/audio are inputs to this scene-source script.
Canonical local cast images never leave work directories."""
import argparse, hashlib, importlib.util, json, os, shutil, subprocess, sys
from pathlib import Path
PIN="80a4d152e7f34c38513b5b0d8279552b41dc468f"
V1="528cd2dfec61b8ef20bd9cd8731ceacacb4be310"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def module(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def verified_package(p, expected):
 m=p/'MANIFEST.json'
 assert sha(m)==expected,(p,sha(m),expected)
 for x in json.loads(m.read_text())['files']:
  q=p/x['path'];assert q.is_relative_to(p) and not q.is_symlink() and q.stat().st_size==x['bytes'] and sha(q)==x['sha256'],q
def call(script,args,env=None,load=None):
 subprocess.run(['blender','-b','--disable-autoexec','-t','2',*([str(load)] if load else ['--factory-startup']),'--python-exit-code','11','-P',str(script),'--',*map(str,args)],env=env,check=True)
def main():
 p=argparse.ArgumentParser();p.add_argument('--v1',type=Path,required=True);p.add_argument('--canonical',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--base-only',action='store_true');a=p.parse_args()
 v1,repo,out=map(lambda x:x.resolve(),(a.v1,a.canonical,a.out))
 assert not out.is_relative_to(v1) and not out.is_relative_to(repo)
 pp=v1/'production-assets'; ss=pp/'source'; hd=pp/'final-candidates/slipper-v1-native1080-av'
 plan=json.loads((hd/'SOURCE_EVEN_PLAN.json').read_text())
 assert plan['canonical_repo_commit']==PIN
 names={'base':'slipper','o':'slipper-s04-o','q':'slipper-s04-q','s05':'slipper-s05-i','s06':'slipper-s06-g','s07':'slipper-s07-h','s08':'slipper-scene08-d'}
 pk={k:ss/n for k,n in names.items()}; base=pk['base']; util=module('prior_q',pk['q']/'render_s04_q.py')
 for k in (['base'] if a.base_only else list(pk)):
  n=names[k]; rules=plan['published_source_package_manifest_sha256']; verified_package(pk[k],rules['slipper-s08-d' if k=='s08' else n])
 m=module('base_replay',base/'render_scene.py')
 m.check_repo(repo)
 out.mkdir(parents=True,exist_ok=False);work=out/'merged';work.mkdir()
 util.verify_files(base,json.loads((base/'MANIFEST.json').read_text()),work)
 if not a.base_only:
  for k in ('o','q'):util.verify_files(pk[k]/'payload',json.loads((pk[k]/'PAYLOAD_MANIFEST.json').read_text()),work)
  util.apply_patch(work)
  for k in ('s05','s06','s07','s08'):
   util.verify_files(pk[k]/'payload',json.loads((pk[k]/'PAYLOAD_MANIFEST.json').read_text()),work)
  hreq=json.loads((pk['s07']/'BASE_REQUIREMENTS.json').read_text())
  for n,h in hreq['portable_source_chain_sha256'].items():assert sha(work/n)==h,n
  dreq=json.loads((pk['s08']/'BASE_REQUIREMENTS.json').read_text())
  assert sha(work/'scene08_return_draft.py')==dreq['source_code_original_and_portable_sha256']
  assert sha(work/'audit/S08_locked_stage_fast_adapter.py')==dreq['portable_adapter_sha256']
 misc=work/'Misc';m.expand_misc(repo,misc);md=next(misc.rglob('textures/Misc'))
 cast=work/m.CAST; m.assemble_blend(cast,json.loads((work/'locked/CAST_E/APPROVAL.json').read_text()),cast)
 local=out/'Slipper_Cast_Runtime.blend'
 env={k:v for k,v in os.environ.items() if not(k.startswith('SL') and (k.endswith('_OUT') or k in ('SL_WIDTH','SL10_CAM')))}
 env.update(JAX_STORYTIME_REPO=str(repo),SL_WIDTH='432',S07_PROVISIONAL_ORIGINAL='1',S08_FAST_PACKED='1',OMP_NUM_THREADS='2')
 call(work/'hydrate_blend.py',[repo,misc,local],env,load=cast);env.update(SLIPPER_CAST_RUNTIME=str(local))
 if not a.base_only:
  proof=pk['s07']/'proof/H_OUTGOING_F2520_RUNTIME.json'; assert sha(proof)==dreq['s07_outgoing_runtime_proof_sha256']
  pr=json.loads(proof.read_text());shutil.copy2(proof,work/'audit/H_OUTGOING_F2520_RUNTIME.json')
  store=out/'restore';subprocess.run([sys.executable,str(pk['s07']/'scripts/restore_selected_pose.py'),'--group','scene07','--member','native/S07_F2520_reopen.blend','--output',str(store)],check=True)
  prior=store/'native/S07_F2520_reopen.blend';assert sha(prior)==pr['public_sanitized_raw_sha256']
  runtime=out/'H_outgoing_local_authorized.blend';check=out/'prior_visual_check.png'
  call(pk['s07']/'scripts/relink_project_misc_hair.py',['--repo',repo,'--misc-dir',md,'--studio-light',work/'lighting/S07_balanced_daylight.sl','--output',runtime,'--render',check],env,load=prior)
  from PIL import Image
  rgb=hashlib.sha256(Image.open(check).convert('RGB').tobytes()).hexdigest()
  assert rgb==pr['accepted_H_F2520_RGB_sha256']==pr['accepted_H_F2550_RGB_sha256'],rgb
  env.update(SLIPPER_S07_OUTGOING_RUNTIME=str(runtime),SLIPPER_S07_OUTGOING_RUNTIME_SHA256=sha(runtime),SLIPPER_S07_OUTGOING_RUNTIME_RGB_SHA256=rgb)
  prior.unlink()
 keep=('JAX_STORYTIME_REPO','SL_WIDTH','S07_PROVISIONAL_ORIGINAL','S08_FAST_PACKED','OMP_NUM_THREADS','SLIPPER_CAST_RUNTIME','SLIPPER_S07_OUTGOING_RUNTIME','SLIPPER_S07_OUTGOING_RUNTIME_SHA256','SLIPPER_S07_OUTGOING_RUNTIME_RGB_SHA256')
 (out/'env_local.json').write_text(json.dumps({k:env[k] for k in keep if k in env},indent=2)+'\n')
 (out/'v1_plan.json').write_text(json.dumps(plan,indent=2)+'\n')
 (out/'source_lock.json').write_text(json.dumps({'base':V1,'canonical':PIN,'packages':{k:sha(pk[k]/'MANIFEST.json') for k in (['base'] if a.base_only else pk)},'runtime_actor_local_only_sha256':sha(local),'first_part':sha(work/'opening_scene1_supportfix.py'),'v1_read_only':True},indent=2)+'\n')
 print('LOCAL_RUNTIME_READY',out,flush=True)
if __name__=='__main__':main()
