"""No-network, non-render canonical donor preflight; only fixed enum IDs, timings and booleans are printed. No raw paths/assets or user information."""
from pathlib import Path
import argparse, json, hashlib, subprocess, time, shutil, sys, os, importlib.metadata, tempfile, zipfile, tarfile
PIN='b4cb036572b96b840bb7bb04b553ddd0688717d7';C6='bddd6cf7a2a739fd7d14a2920cca8d73e284af033abcaa3d68deda1f8a25531d';BLOB='56b3a1e85ab8344bce2a63cc3ffa8ddb258703bc'
def run():
 p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,required=True);p.add_argument('--blender',default='blender');p.add_argument('--stage-parent',type=Path,required=True);p.add_argument('--builder',type=Path,required=True);a=p.parse_args();r=a.repo.resolve();w=a.stage_parent.resolve();b=a.builder.resolve()
 start=time.monotonic();checks=[]
 class Fail(Exception):pass
 def check(label,func):
  try:ok=bool(func())
  except Exception:ok=False
  checks.append(dict(check=label,pass_check=ok,elapsed_ms=round((time.monotonic()-start)*1000)));print(json.dumps(checks[-1]),flush=True)
  if not ok:raise Fail()
 def git(*v):return subprocess.check_output(['git','-C',str(r),*v],env={**os.environ,'GIT_NO_LAZY_FETCH':'1','GIT_TERMINAL_PROMPT':'0'},stderr=subprocess.DEVNULL)
 sha=lambda p:hashlib.sha256(p).hexdigest()
 try:
  check('RUNNER_TEMP_WRITE',lambda:w.is_dir() and os.access(w,os.W_OK) and r!=w and not w.is_relative_to(r))
  check('BUILDER_PACKED',lambda:b.is_file() and b.with_name('redhead_native.py').is_file())
  check('GIT_PIN_HEAD',lambda:git('rev-parse','HEAD').decode().strip()==PIN and git('rev-parse',PIN+'^{commit}').decode().strip()==PIN)
  import runpy
  check('BUILDER_MODULE_IMPORT',lambda:bool(runpy.run_path(str(b)).get('FILES')))
  files=runpy.run_path(str(b))['FILES'];fk='handoff/face/RbxFacePanelRig_v0.1_MrXen0.zip'
  check('FACE_BLOB_PIN',lambda:git('rev-parse',PIN+':'+fk).decode().strip()==BLOB)
  for i,(fn,(_,fingerprint)) in enumerate(files.items()):
   check('CHECKOUT_FILE_%02d'%i,lambda:(r/fn).is_file() and sha((r/fn).read_bytes())==fingerprint)
   check('OBJECT_FILE_%02d'%i,lambda:sha(git('show',PIN+':'+fn))==fingerprint)
  trans=json.loads((r/'production-assets/source/teacher/TRANSPORT.json').read_text())['groups']['cast']
  check('C6_MANIFEST_COUNT',lambda:len(trans['parts'])==2);chunks=[]
  for idx,row in enumerate(trans['parts']):
   fn='production-assets/source/teacher/'+row['path']
   check('C6_PART_WORKTREE_%02d'%idx,lambda:(r/fn).is_file() and sha((r/fn).read_bytes())==row['sha256'])
   bb=git('show',PIN+':'+fn);check('C6_PART_OBJECT_%02d'%idx,lambda:len(bb)==row['bytes'] and sha(bb)==row['sha256']);chunks.append(bb)
  check('C6_ZSTD_ARCHIVE',lambda:sha(b''.join(chunks))==trans['archive']['sha256'])
  check('TAR_ZSTD_ON_PATH',lambda:shutil.which('tar') and shutil.which('zstd'))
  with tempfile.TemporaryDirectory(dir=w) as td:
   z=Path(td)/'cast.tar.zst';z.write_bytes(b''.join(chunks))
   check('TAR_C6_EXTRACT',lambda:sha(subprocess.check_output(['tar','--zstd','-xOf',str(z),'cast/Teacher_C6_EDITABLE.blend'],stderr=subprocess.DEVNULL))==C6)
  check('FACE_ZIP_CONTENTS',lambda:sum(x.filename.endswith('/textures/Misc/texture.0018.png') for x in zipfile.ZipFile(r/fk).infolist())==1)
  check('BLENDER_432',lambda:subprocess.check_output([a.blender,'--version'],stderr=subprocess.DEVNULL).splitlines()[0]==b'Blender 4.3.2')
  check('PILLOW_13_IMPORT',lambda:__import__('PIL').__version__=='13.0.0');check('NUMPY_235_IMPORT',lambda:__import__('numpy').__version__=='2.3.5')
  print('JAX_REDHEAD_PREFLIGHT_OK',flush=True)
 except Fail:raise SystemExit(2)
 except Exception:print('JAX_REDHEAD_PREFLIGHT_UNCLASSIFIED',flush=True);raise SystemExit(3)
if __name__=='__main__':run()
