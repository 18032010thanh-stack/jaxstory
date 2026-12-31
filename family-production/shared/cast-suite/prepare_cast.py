#!/usr/bin/env python3
"""Hydrate approved actor(s) on a single ephemeral worker, source code only. Never render or publish.
CLI: prepare_cast.py --repo PINNED_FAMILY_CHECKOUT --stage "$RUNNER_TEMP/jax-cast" --actors Redhead Dad Mom Brother BabySister Grandpa --blender blender
Only source script files belong in the public code repo. NEVER store/upload .blend, face pixels, private files or logs from the stage.
"""
import argparse, pathlib, json, os, subprocess, sys, shutil, hashlib
from pathlib import Path
PIN='b4cb036572b96b840bb7bb04b553ddd0688717d7'
def must(x,why):
 if not x:raise SystemExit('cast preparation failed: '+why)
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--repo',type=Path,required=True);p.add_argument('--stage',type=Path,required=True);p.add_argument('--blender',default='blender');p.add_argument('--actors',nargs='+',choices=['Redhead','Dad','Mom','Brother','BabySister','Grandpa','Grandma'],required=True);a=p.parse_args()
 kit=Path(__file__).parent.resolve();r=a.repo.resolve(strict=True);w=a.stage.resolve();needed=set(a.actors);bi=shutil.which(a.blender)
 must(bi and subprocess.check_output([bi,'--version'],text=True).splitlines()[0]=='Blender 4.3.2','Blender 4.3.2 required');must(subprocess.check_output(['git','-C',str(r),'rev-parse','HEAD'],text=True).strip()==PIN,'wrong canonical source checkout');must(w!=r and not w.is_relative_to(r) and not r.is_relative_to(w),'temp/checkouts overlap')
 if os.getenv('GITHUB_ACTIONS')=='true':
  rt=Path(os.environ['RUNNER_TEMP']).resolve();must(w!=rt and w.is_relative_to(rt),'output must be a private subdirectory of RUNNER_TEMP')
 must(not w.exists() or (w.is_dir() and not any(w.iterdir())),'empty new temp directory required')
 os.umask(0o077);w.mkdir(parents=True,exist_ok=True,mode=0o700)
 py=sys.executable;outputs={}
 def run(tag,args,env=None):
  with (w/(tag+'.private-log')).open('wb') as f:
   cp=subprocess.run([str(s) for s in args],stdout=f,stderr=subprocess.STDOUT,env=env)
  must(cp.returncode==0,'failed '+tag+'; private logs remain ephemeral; do not post them')
 if needed&{'Redhead','BabySister','Grandpa','Grandma'}:
  run('compile-redhead',[py,kit/'redhead/prepare_redhead.py','--repo',r,'--stage',w/'redhead','--blender',bi])
  if 'Redhead' in needed:outputs['Redhead']=('redhead/Family-Redhead-Actor-Only.blend',None)
 if needed&{'Mom','Brother','Dad'}:
  run('compile-slipper',[py,kit/'slipper/build_slipper_actors.py','--repo',r,'--stage',w/'slipper','--blender',bi])
  for name in ['Mom','Brother']:
   if name in needed:outputs[name]=('slipper/Family-'+name+'-Actor-Only.blend',None)
 if 'Dad' in needed:
  found=[p.parent for p in (w/'slipper/misc').rglob('texture.0032.png') if p.parent.name=='Misc'];must(len(found)==1,'canonical Misc collection ambiguous')
  run('compile-dad',[bi,'-t','2','--disable-autoexec','--factory-startup','-b','--python-exit-code','7','--python',kit/'dad/prepare_family_dad.py','--','--repo',r,'--slipper-native',w/'slipper/slipper-hydrated.blend','--misc-dir',found[0],'--out',w/'Dad.blend','--report',w/'Dad-receipt.json']);outputs['Dad']=('Dad.blend',None)
 if needed&{'BabySister','Grandpa','Grandma'}:
  env={**os.environ,'FAMILY_BUILD_DIR':str(w/'support'),'FAMILY_PINNED_REPO':str(r),'FAMILY_C6_EDITABLE':str(w/'redhead/donor/Teacher_C6_EDITABLE.blend'),'BLENDER':bi}
  run('compile-support',[py,kit/'support/prepare_support.py'],env=env)
  for name in sorted(needed&{'BabySister','Grandpa','Grandma'}):outputs[name]=('support/family-support/Family-Spelling-Support.blend',name)
 result={}
 for name,(rel,sel) in sorted(outputs.items()):
  fp=w/rel;must(fp.is_file(),'missing declared actor '+name);result[name]=dict(path=rel,collection=sel,bytes=fp.stat().st_size,sha256=hashlib.sha256(fp.read_bytes()).hexdigest())
 (w/'cast-index.local.json').write_text(json.dumps(dict(source_pin=PIN,actors=result,not_rendered=True,stage='temporary use only; source license/approval does not grant redistribution of natives or raw source files'),indent=2))
 print('Verified requested native cast in private temporary storage. No render or raw artifact publication.')
if __name__=='__main__':main()
