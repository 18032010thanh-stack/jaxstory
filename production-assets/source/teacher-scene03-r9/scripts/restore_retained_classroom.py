"""Copy only the five locked R7 classroom pose files into the current R9 restored tree."""
import argparse,hashlib,json,shutil
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--prior-release',type=Path,required=True,help='Downloaded R7 package root (contains matching TRANSPORT.json)')
p.add_argument('--prior-restored',type=Path,required=True,help='R7 restored output root')
p.add_argument('--output',type=Path,required=True,help='Current R9 restored output root')
a=p.parse_args()
d=json.loads((Path(__file__).resolve().parent.parent/'DEPENDENCIES.json').read_text())['retained_previous_release']
def sha(f):
 with f.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
manifest=a.prior_release.resolve()/'TRANSPORT.json'
assert manifest.is_file() and sha(manifest)==d['manifest_sha256'],'Wrong prior canonical R7 transport manifest'
pgroup=json.loads(manifest.read_text())['groups'][d['group']]['files']
previous={x['path']:x for x in pgroup}
todo=[]
for x in d['retained_poses']:
 name=x['path'];assert name.startswith('native/S03_Classroom_') and name.endswith('.blend') and previous.get(name)==x
 src=a.prior_restored.resolve()/name;dest=a.output.resolve()/name
 assert src.is_file() and not src.is_symlink() and src.stat().st_size==x['bytes'] and sha(src)==x['sha256'],name
 if dest.exists():assert dest.is_file() and not dest.is_symlink() and sha(dest)==x['sha256'],name
 todo.append((src,dest,name))
for src,dest,name in todo:
 if not dest.exists():dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dest)
 print('Verified retained classroom pose',name)
