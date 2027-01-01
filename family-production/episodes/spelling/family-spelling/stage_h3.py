"""Stage H3 only, no renders, no network. Precondition: separately verified neutral original-actor donor snapshot."""
from pathlib import Path
import sys,os,subprocess,shutil,json,hashlib,argparse
p=argparse.ArgumentParser();p.add_argument('--verified-cast',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();job=a.out.resolve();cast=a.verified_cast.resolve();safe=Path(__file__).resolve().parent
if 'RUNNER_TEMP' in os.environ:assert job.is_relative_to(Path(os.environ['RUNNER_TEMP']).resolve())
job.mkdir(parents=True,exist_ok=False)
def read(f): return json.loads(f.read_text())
def wr(f,d): f.write_text(json.dumps(d,indent=2)+'\n')
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
R=read(cast/'verified-neutral-cast.json');E=read(safe/'expected-neutral-actor-identities.json');D=read(cast/'donor.json')
assert set(E)=={'Dad','BabySister','Redhead'} and R['actual_identities']==D['actor_identities']==E and D['method']=='actual-loaded-blender-style-v1' and R['official_neutral_snapshot_sha256']==sha(cast/'donor.json')
for f in ['verified-neutral-cast.json','donor.json']:shutil.copyfile(cast/f,job/f)
for f in ['source-clock.json','expected-neutral-actor-identities.json']:shutil.copyfile(safe/f,job/f)
shutil.copyfile(safe/'birthday_rake_authoring.py',job/'authoring.py');(job/'donors').mkdir()
for n,h in R['inputs'].items():
 assert n in ['dad.blend','redhead.blend','support.blend'] and sha(cast/'donors'/n)==h;shutil.copyfile(cast/'donors'/n,job/'donors'/n)
for f in (safe/'job-template').iterdir():
 assert f.suffix in {'.json','.txt','.srt'};shutil.copyfile(f,job/f.name)
# All comparisons use the fixed original pin and fixed identity hashes from the producer's approved original donor. Do not rewrite approves/identity/timecode.
w=job/'redhead-outfit-witness.json';o=read(w);o['source_original_redhead_binary_sha256']=o['source_redhead_blend']['sha256'];o['source_redhead_blend']['sha256']=R['inputs']['redhead.blend'];wr(w,o)
ev=job/'canonical-donor-evidence.json';e=read(ev);e['subject_files_as_original_preparation']=e['subject_files'].copy()
for n,h in R['inputs'].items():e['subject_files']['donors/'+n]=h
e['actual_neutral_equivalence_receipt']={'path':'verified-neutral-cast.json','sha256':sha(job/'verified-neutral-cast.json')};wr(ev,e)
for n in ['actor-role-map.json','contract.json']:
 f=job/n;x=read(f);x['targets']['Redhead']['outfit_witness']['sha256']=sha(w)
 if n=='contract.json':
  x['project']['canonical_donor_evidence']['sha256']=sha(ev);x['donor_snapshot_sha256']=sha(job/'donor.json')
 wr(f,x)
subprocess.run([os.environ.get('BLENDER','blender'),'-b','-t','2','--disable-autoexec','--python-exit-code','65','-P',str(job/'authoring.py')],check=True)
assert (job/'native.blend').stat().st_size>0 and read(job/'inventory.json')['actors'].keys()==E.keys()
z=read(job/'spec.json');names=['spec.json',z['source_clock'],z['native_blend'],*z['dependencies']]
assert len(names)==len(set(names)) and read(job/'contract.json')['donor_snapshot_sha256']==sha(job/z['donor_snapshot']), 'immutable input closure duplicate/mismatch'
print('H3_NATIVE_PREPARED',sha(job/'native.blend'), 'NOT APPROVED: requires native evidence, current producer/independent/root review and visual gates')
