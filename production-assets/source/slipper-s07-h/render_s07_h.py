"""Layered exact native Slipper S07-H provisional source replay.
Prior packages remain immutable; no original reference or media is needed."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,os,shutil,subprocess,sys,tempfile
HERE=Path(__file__).resolve().parent;NATIVE=range(1936,2551);SMOKE=[1970,2076,2265,2485,2520]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def module(n,p):
 spec=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def verify(p):
 j=json.loads((p/'MANIFEST.json').read_text())
 for x in j['files']:
  r=Path(x['path']);assert not r.is_absolute() and '..' not in r.parts;f=p/r
  assert not f.is_symlink() and f.stat().st_size==x['bytes'] and sha(f)==x['sha256'],r
def run_blender(blender,script,args,env,load=None):
 cmd=[blender,'-b','--disable-autoexec','-t','1']+([str(load)]if load else ['--factory-startup'])
 subprocess.run(cmd+['--python-exit-code','11','-P',str(script),'--',*map(str,args)],env=env,check=True)
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for k in ('base','o','q','s05','s06','repo','out'):p.add_argument('--'+k,type=Path,required=True)
 p.add_argument('--blender',default='blender');p.add_argument('--frames',nargs='+',type=int);p.add_argument('--smoke',action='store_true');p.add_argument('--metadata-only',action='store_true')
 a=p.parse_args();pkgs={k:getattr(a,k).resolve() for k in ('base','o','q','s05','s06')};repo=a.repo.resolve();out=a.out.resolve()
 assert all(not out.is_relative_to(x) for x in (*pkgs.values(),HERE))
 req=json.loads((HERE/'BASE_REQUIREMENTS.json').read_text())
 for k,pkg in pkgs.items():
  assert sha(pkg/'MANIFEST.json')==req[k+'_manifest_sha256'];verify(pkg)
 if (HERE/'MANIFEST.json').is_file():verify(HERE)
 util=module('prior_q',pkgs['q']/'render_s04_q.py');frames=sorted(set(a.frames or (SMOKE if a.smoke else NATIVE)));assert frames and all(f in NATIVE for f in frames)
 out.mkdir(parents=True,exist_ok=True)
 with tempfile.TemporaryDirectory(prefix='slipper_s07_replay_',dir=out.parent) as tmp:
  W=Path(tmp);work=W/'merged';work.mkdir();util.verify_files(pkgs['base'],json.loads((pkgs['base']/'MANIFEST.json').read_text()),work)
  for k in ('o','q'):util.verify_files(pkgs[k]/'payload',json.loads((pkgs[k]/'PAYLOAD_MANIFEST.json').read_text()),work)
  util.apply_patch(work)
  for pkg in (pkgs['s05'],pkgs['s06'],HERE):util.verify_files(pkg/'payload',json.loads((pkg/'PAYLOAD_MANIFEST.json').read_text()),work)
  # Verify current source chain and actual prior G outgoing lock.
  for n,h in req['portable_source_chain_sha256'].items():assert sha(work/n)==h
  prev=json.loads((work/'locked/SCENE06_APPROVAL.json').read_text())
  assert prev['status']=='INDEPENDENT_SCENE_PASS' and prev['actual_sha256']==req['actual_current_predecessor_sha256']
  for key,ck in (('source_code','source_code_sha256'),('immutable_base_F','immutable_base_F_sha256'),('motion_config','motion_config_sha256'),('award_config','award_config_sha256'),('outgoing_state','outgoing_state_sha256')):assert sha(work/prev[key])==prev[ck],key
  m=module('base_replay',work/'render_scene.py');m.check_repo(repo)
  misc=work/'Misc';m.expand_misc(repo,misc);cast=work/m.CAST
  acl=json.loads((work/'locked/CAST_E/APPROVAL.json').read_text());m.assemble_blend(cast,acl,cast)
  local=W/'Slipper_Cast_Runtime.blend';env=os.environ.copy()
  for k in tuple(env):
   if k.startswith('SL') and (k.endswith('_OUT') or k in ('SL_WIDTH','SL10_CAM')):env.pop(k)
  env.update(JAX_STORYTIME_REPO=str(repo),SL_WIDTH='432',S07_PROVISIONAL_ORIGINAL='1',OMP_NUM_THREADS='1',SLIPPER_CURRENT_OUTPUT=str(out/'S07'),SCENE07_OUT=str(out/'S07'))
  run_blender(a.blender,work/'hydrate_blend.py',[repo,misc,local],env,load=cast);env.update(SLIPPER_CAST_RUNTIME=str(local))
  run_blender(a.blender,work/'audit/scene07_portable_replay.py',['metadata' if a.metadata_only else 'render',*frames],env)
  if not a.metadata_only:
   cap=module('caption_s07_h',work/'caption_s07_h.py');movie=out/'S07_H_current_raw_source_replay_provisional_silent.mp4' if frames==list(NATIVE) else None
   got=cap.caption(out/'S07',out/'S07_captioned',movie);assert got==frames
if __name__=='__main__':main()
