#!/usr/bin/env python3
"""Hydrate one authorized JAX Family Redhead privately on a runner. SOURCE CODE ONLY; no render/publish step.
Usage: python3 prepare_redhead.py --repo /path/to/checked-out/jaxstory --stage "$RUNNER_TEMP/redhead-private" --blender blender
The repository must contain the pinned git objects. An existing empty stage outside the repository is allowed.
"""
import argparse, hashlib, json, os, pathlib, re, shutil, subprocess, sys, tarfile, tempfile, zipfile
from pathlib import Path
PIN='b4cb036572b96b840bb7bb04b553ddd0688717d7';BASE='80a4d152e7f34c38513b5b0d8279552b41dc468f'
TEXTURE_BLOB='56b3a1e85ab8344bce2a63cc3ffa8ddb258703bc'
FILES={
'production-assets/source/teacher/TRANSPORT.json':('sources/C6-transport.json','fd24f99562f0de1485e5367a94ed71514d7375d13ec0e456a07ceac91c5abe6d'),
'production-assets/source/teacher/scripts/relink_project_misc.py':('sources/relink_project_misc.py','8608a51e7b2a04505cf138ea9d3c640853940130de1e4d5aaae8fc221e366b28'),
'astra/pa10/stage.py':('sources/stage.py','c84076cbaddffa4e583ac01946e850c0e1f785ac2a439378355b9507ad304fea'),
'astra/pa10/fabric.py':('sources/fabric.py','66b570c1f9f4075646594474fde1f3f97861d8bf514810870c56ebd6adf965ff'),
'JAX_FAMILY_REDHEAD.jpg':('sources/approved-reference.jpg','117ccd9ffd96ebc58614dcd3e82d8dada7dcc3785c442ac471a4dfc0a555d17b'),
'handoff/face/RbxFacePanelRig_v0.1_MrXen0.zip':('donor/face-source.zip','4d5f34b6c796979abba2c9a845d3f81625b630a953684bffee3249cf2a84a89f')}
def check(x,msg):
 if not x:raise SystemExit('prepare-redhead: '+msg)
def sha(x):return hashlib.sha256(x).hexdigest()
def git(repo,*args):return subprocess.check_output(['git','-C',str(repo),*args],stderr=subprocess.DEVNULL)
def run_muted(cmd,cwd,log):
 with log.open('wb') as out: r=subprocess.run(cmd,cwd=cwd,stdout=out,stderr=subprocess.STDOUT)
 check(r.returncode==0,'private preparation failed; inspect local task log without publishing private files')
def main():
 pp=argparse.ArgumentParser(description=__doc__);pp.add_argument('--repo',type=Path,required=True);pp.add_argument('--stage',type=Path,required=True);pp.add_argument('--blender',default='blender');a=pp.parse_args()
 repo=a.repo.resolve(strict=True);stage=a.stage.resolve()
 check(stage!=repo and not stage.is_relative_to(repo) and not repo.is_relative_to(stage),'stage must be outside checkout')
 if os.environ.get('GITHUB_ACTIONS')=='true':
  rt=Path(os.environ['RUNNER_TEMP']).resolve(strict=True);check(stage.is_relative_to(rt) and stage!=rt,'runner stage must be a new dedicated subdirectory of RUNNER_TEMP')
 check(not stage.exists() or (stage.is_dir() and not any(stage.iterdir())),'stage must be new/empty')
 os.umask(0o077);stage.mkdir(mode=0o700,parents=True,exist_ok=True)
 for sub in ['sources','donor/fabric','donor/Misc','proof']: (stage/sub).mkdir(mode=0o700,parents=True,exist_ok=True)
 check(git(repo,'rev-parse',PIN+'^{commit}').decode().strip()==PIN,'canonical family commit is not available')
 key='handoff/face/RbxFacePanelRig_v0.1_MrXen0.zip'
 check(git(repo,'rev-parse',PIN+':'+key).decode().strip()==TEXTURE_BLOB,'FacePanel canonical blob does not match author bootstrap')
 # Exact blob is identical to BASE per pinned pipeline bootstrap; no need branch or untrusted HEAD/remote.
 for path,(name,wanted) in FILES.items():
  x=git(repo,'show',PIN+':'+path); check(sha(x)==wanted,'pinned source checksum mismatch: '+path);(stage/name).write_bytes(x)
 g=json.loads((stage/'sources/C6-transport.json').read_text())['groups']['cast'];p=stage/'donor/cast.tar.zst'
 with p.open('wb') as f:
  for row in g['parts']:
   bb=git(repo,'show',PIN+':production-assets/source/teacher/'+row['path'])
   check(len(bb)==row['bytes'] and sha(bb)==row['sha256'],'C6 part mismatch');f.write(bb)
 check(sha(p.read_bytes())==g['archive']['sha256'],'C6 whole transport digest mismatch')
 native=stage/'donor/Teacher_C6_EDITABLE.blend'
 with native.open('wb') as fw:
  subprocess.run(['tar','--zstd','-xOf',str(p),'cast/Teacher_C6_EDITABLE.blend'],check=True,stdout=fw,stderr=subprocess.DEVNULL)
 check(native.stat().st_size==52054188 and sha(native.read_bytes())=='bddd6cf7a2a739fd7d14a2920cca8d73e284af033abcaa3d68deda1f8a25531d','C6 donor digest mismatch')
 ids={1,18,25,44,98,102,133};got=set()
 with zipfile.ZipFile(stage/'donor/face-source.zip') as z:
  for ent in z.infolist():
   m=re.search(r'/textures/Misc/texture\.(\d{4})\.png$',ent.filename);i=int(m[1]) if m else None
   if i not in ids:continue
   check(i not in got and ent.file_size<12_000_000,'unexpected face resource');got.add(i)
   (stage/'donor/Misc'/f'texture.{i:04d}.png').write_bytes(z.read(ent))
 check(ids==got,'incomplete required canonical expression states')
 # Reconstruct the original deterministic actor wardrobe from Family's own source, then use actor-only native recipe.
 run_muted([sys.executable,str(stage/'sources/fabric.py')],stage/'donor/fabric',stage/'proof/fabric.local-log')
 blender=shutil.which(a.blender);check(bool(blender),'Blender 4.3.2 needed')
 vers=subprocess.check_output([blender,'--version'],text=True).splitlines()[0];check(vers=='Blender 4.3.2','use pinned Blender 4.3.2')
 script=Path(__file__).with_name('redhead_native.py').resolve(strict=True)
 for verify in [False,True]:
  native_input=stage/'Family-Redhead-Actor-Only.blend' if verify else native
  cmd=[blender,'-t','2','--disable-autoexec','-b',str(native_input),'--python-exit-code','4','--python',str(script)]
  if verify:cmd+=['--','--verify']
  run_muted(cmd,stage,stage/'proof'/('reopen.local-log' if verify else 'build.local-log'))
 proof=json.loads((stage/'proof/actor-clean-reopen.json').read_text())
 reference=json.loads((stage/'proof/actor-created.json').read_text())
 check(proof['rig_geometry_hash']=='c8b27a1e0fff8d1f73601c81eaa155b797e46d8a42d16fc3b758280ec2454c78' and proof['clean_objects']==15 and set(proof['checked_switched_faces'])==ids,'actual reconstruction differs')
 check(sha((stage/'Family-Redhead-Actor-Only.blend').read_bytes())==proof['sha256'],'reopened artifact changed')
 out=dict(scope='actual non-render actor-only hydration + independent process reopen; no appearance/episode PASS',canonical_family_commit=PIN,canonical_source_commit=BASE,rig_geometry_sha256=proof['rig_geometry_hash'],objects=proof['clean_objects'],states_sorted=sorted(ids),wardrobe_sha256=reference['wardrobe_files'],actor_native_sha256=proof['sha256'],actor_native_bytes=proof['file_bytes'])
 (stage/'PUBLIC-NUMERIC-RECEIPT.json').write_text(json.dumps(out,sort_keys=True,indent=2))
 print('Prepared Redhead privately; authentic geometry, wardrobe bindings and 7 packed expression states verified. No render. No raw artifacts published.')
if __name__=='__main__':main()
