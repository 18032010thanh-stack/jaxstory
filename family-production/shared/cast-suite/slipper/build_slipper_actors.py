"""Restore canonical Slipper in a disposable runner directory. Never renders or uploads."""
from pathlib import Path
import argparse,sys,os,json,hashlib,subprocess as sp,runpy,shutil
PIN='b4cb036572b96b840bb7bb04b553ddd0688717d7'
APPROVED='a504aaaf6cab73ec20d24e2098957a73d7c6530f6267594f62f31a4a08f3b666'
BLOBS={'assets/cast/dad/acc_63690008.png':'ff634f98fb331b5cc4cb74e0ac6ba327ec33e051','assets/cast/jax/acc_14603381296.png':'747f4e25f4ba4e315805be675d69ef05e49a9bef','handoff/face/RbxFacePanelRig_v0.1_MrXen0.zip':'56b3a1e85ab8344bce2a63cc3ffa8ddb258703bc','handoff/face/exporter-773bc81.zip':'999f48296fb474ac511a0137315328f34670b639','lab/Dad-Tank-V2.blend':'c2e26ec52e212de5d39616b8bc088afbbd701a7c'}
def check(ok,msg):
 if not ok:raise RuntimeError(msg)
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--repo',required=True,type=Path);ap.add_argument('--stage',required=True,type=Path);ap.add_argument('--blender',default='blender');a=ap.parse_args();os.umask(0o077)
 r=a.repo.resolve(strict=True);w=a.stage.resolve();s=r/'production-assets/source/slipper';h=Path(__file__).resolve().parent
 check(not w.is_relative_to(r) and not r.is_relative_to(w),'stage overlaps repo');check(not w.exists() or (w.is_dir() and not any(w.iterdir())),'requires fresh, empty private stage')
 if os.getenv('GITHUB_ACTIONS')=='true':
  t=Path(os.environ['RUNNER_TEMP']).resolve(strict=True);check(w!=t and w.is_relative_to(t),'stage must be inside RUNNER_TEMP')
 w.mkdir(parents=True,exist_ok=True,mode=0o700);blender=shutil.which(a.blender);check(blender is not None,'Blender unavailable')
 check(sp.check_output([blender,'--version'],text=True).splitlines()[0]=='Blender 4.3.2','requires Blender 4.3.2')
 def git(*args):return sp.check_output(['git','-C',str(r),*args],text=True).strip()
 check(git('rev-parse','HEAD')==PIN,'wrong checkout')
 check(not git('status','--porcelain','--untracked-files=no','--','production-assets/source/slipper',*BLOBS),'dirty pinned inputs')
 for p,hsh in BLOBS.items():check(git('rev-parse',PIN+':'+p)==hsh==git('hash-object',p),'canonical dependency changed')
 v=runpy.run_path(str(s/'render_scene.py'));l=json.loads((s/'locked/CAST_E/APPROVAL.json').read_text());check(l['sha256']==APPROVED,'portable approval changed')
 src=w/'slipper-portable.blend';v['assemble_blend'](s/v['CAST'],l,src);v['expand_misc'](r,w/'misc')
 def run(label,load,script,args):
  cmd=[blender,'--disable-autoexec','-b','-t','1']+([str(load)] if load else ['--factory-startup'])+['--python-exit-code','2','-P',str(script),'--',*map(str,args)]
  with (w/(label+'.private-log')).open('wb') as fp:rc=sp.run(cmd,stdout=fp,stderr=sp.STDOUT,cwd=w).returncode
  check(rc==0,'native reconstruction failed: '+label)
 run('hydrate',src,s/'hydrate_blend.py',[r,w/'misc',w/'slipper-hydrated.blend'])
 for who in ('Mom','Brother'):
  out=w/f'Family-{who}-Actor-Only.blend';run('derive-'+who,None,h/'extract_donors.py',[r,w,who,'make']);run('verify-'+who,out,h/'extract_donors.py',[r,w,who,'check'])
  z=json.loads((w/(who+'-clean-reopen.json')).read_text());check(len(z['verified_exact_six_body_geometry_signatures'])==6 and len(z['visible_meshes'])=={'Mom':23,'Brother':15}[who],'role/mask not reproducible')
 print('Verified two canonical roles and masks; no render.')
if __name__=='__main__':main()
