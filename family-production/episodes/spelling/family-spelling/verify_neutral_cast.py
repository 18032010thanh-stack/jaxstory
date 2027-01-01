"""Check original-actor semantic identity in temporary runner staging before using independently built binary donors."""
import shutil,os,sys,json,hashlib,subprocess,argparse
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);ap.add_argument('--pinned-repo',type=Path,required=True)
for role in ('support','redhead','dad'):ap.add_argument('--'+role,type=Path,required=True)
a=ap.parse_args(); here=Path(__file__).resolve().parent;dest=a.out.resolve()
if os.environ.get('RUNNER_TEMP'):assert dest.is_relative_to(Path(os.environ['RUNNER_TEMP']).resolve())
dest.mkdir(parents=True,exist_ok=False);(dest/'donors').mkdir()
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
for orig,to in [('neutral_actor_authoring.py','authoring.py'),('neutral-spec.json','spec.json'),('source-clock.json','source-clock.json'),('expected-neutral-actor-identities.json','expected-neutral-actor-identities.json')]:shutil.copyfile(here/orig,dest/to)
inputs={}
for name in ('support','redhead','dad'):
 f=getattr(a,name);assert f.is_file();o=dest/'donors'/(name+'.blend');shutil.copyfile(f,o);inputs[o.name]=sha(o)
(dest/'runner-donor-inputs.json').write_text(json.dumps(inputs,sort_keys=True))
v1=a.pinned_repo/'production-v1-system/v1.py';assert sha(v1)=='684db5545c178356e17bc5ff816e7f5204aca3a7f57744adf71defadd19c0abb'
subprocess.run([os.environ.get('BLENDER','blender'),'-b','-t','2','--disable-autoexec','--python-exit-code','65','-P',str(dest/'authoring.py')],check=True)
out=dest/'donor.json';subprocess.run([sys.executable,str(v1),'style-collect',str(dest),str(out),'--threads','2'],check=True)
don=json.loads(out.read_text());expected=json.loads((here/'expected-neutral-actor-identities.json').read_text());assert don['method']=='actual-loaded-blender-style-v1' and don['actor_identities']==expected, 'Refusing incompatible native actor identity'
assert all(sha(dest/'donors'/n)==h for n,h in inputs.items())
r={'inputs':inputs,'actual_identities':expected,'official_neutral_snapshot_sha256':sha(out),'warning':'Run parent job guards and actual per-frame independent QA again; neutral equivalence is not visual approval.'}
(dest/'verified-neutral-cast.json').write_text(json.dumps(r,indent=2));print('VERIFIED_NATIVE_ACTOR_IDENTITIES',list(sorted(expected)))
