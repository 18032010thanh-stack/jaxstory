"""Separate V1.1 later scene authoring checkpoint. Never render, dispatch, or alter opening S01.
Pass exact authorized/recreated unscoped R13 portable native folder from prepare_episode.py."""
from pathlib import Path
import argparse,shutil,subprocess,hashlib,json
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--r13',type=Path,required=True);p.add_argument('--work',type=Path,required=True);p.add_argument('--blender',type=Path,required=True);p.add_argument('--threads',type=int,default=3)
x=p.parse_args();src=x.r13.resolve();work=x.work.resolve();pkg=Path(__file__).resolve().parent
assert (src/'native.blend').is_file() and not work.exists()
work.mkdir(parents=True)
for name in ('private-texture-dependencies.json','native.blend'):shutil.copyfile(src/name,work/name)
shutil.copytree(src/'packed-texture-deps',work/'packed-texture-deps')
inputs=json.loads((work/'private-texture-dependencies.json').read_text())['files']
for name,meta in inputs.items():assert hashlib.sha256((work/name).read_bytes()).hexdigest()==meta['sha256']
def run(native,script,*outs):subprocess.run([str(x.blender.resolve()),'-b',str(native),'-t',str(x.threads),'--disable-autoexec','--python-exit-code','1','-P',str(pkg/script),'--',*map(str,outs)],check=True)
cur=work/'native.blend'
for n,script in [(14,'later_scene_finish.py'),(16,'later_scene_contacts_r16.py'),(17,'later_scene_clearance_r17.py'),(18,'later_scene_settle_r18.py')]:
 nxt=work/f'native-r{n}-later.blend';run(cur,script,nxt);cur=nxt
run(cur,'preflight.py',work/'preflight-r18.json')
run(cur,'later_scene_semantic_check.py',work/'later-semantic-r18.json')
# Use the same actual evaluated collision algorithm, explicitly whole later scene window.
run(cur,'active_collision_later.py',work/'active-r18-all.json')
print('Later candidate native',hashlib.sha256(cur.read_bytes()).hexdigest(),'independent QA and official provider still required')
