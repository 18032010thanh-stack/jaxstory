"""Data-only natural actor authoring from the original Family commit. No rendered/artifact files are published."""
import os,sys,zipfile,re,subprocess,hashlib
from pathlib import Path
scripts=Path(__file__).resolve().parent
repo=Path(os.environ['FAMILY_PINNED_REPO']).resolve()
tmp=Path(os.environ['FAMILY_BUILD_DIR']).resolve(); tmp.mkdir(parents=True,exist_ok=True)
if 'RUNNER_TEMP' in os.environ and not tmp.is_relative_to(Path(os.environ['RUNNER_TEMP']).resolve()):raise ValueError('location must be under runner temporary directory')
assert Path(os.environ['FAMILY_C6_EDITABLE']).is_file()
arc=repo/'handoff/face/RbxFacePanelRig_v0.1_MrXen0.zip'
assert hashlib.sha256(arc.read_bytes()).hexdigest()=='4d5f34b6c796979abba2c9a845d3f81625b630a953684bffee3249cf2a84a89f'
misc=tmp/'family-support/misc';misc.mkdir(parents=True,exist_ok=True)
with zipfile.ZipFile(arc) as z:
 expected={47,115,48,59,96,102};matched=set()
 for f in z.infolist():
  m=re.search(r'/Misc/texture\.(\d+)\.png$',f.filename)
  if not m:continue
  i=int(m[1])
  if i not in expected:continue
  assert i not in matched and 1<f.file_size<1000000
  data=z.read(f);assert data[:8]==bytes.fromhex('89504e470d0a1a0a');(misc/f'{i:04d}.png').write_bytes(data);matched.add(i)
 assert matched==expected
run=lambda *args:subprocess.run(args,check=True)
run(sys.executable,str(scripts/'family_support_garments.py'))
blender=os.environ.get('BLENDER','blender')
args=['-t','2','-noaudio','--factory-startup','--disable-autoexec','--python-exit-code','65','-P',str(scripts/'family_support_authoring.py')]
run(blender,'-b',*args)
run(blender,'-b',str(tmp/'family-support/Family-Spelling-Support.blend'),*args,'--','--verify')
assert (tmp/'support-reopen.json').exists()
