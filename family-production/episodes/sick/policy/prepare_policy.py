"""Build a code-only fresh S05 staging contract. Does NOT authorize physical/image/motion/audio approval."""
import argparse,hashlib,json,os,shutil,sys,subprocess
from pathlib import Path
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def write(p,o):p.write_text(json.dumps(o,indent=2,sort_keys=True,ensure_ascii=False)+'\n')
def main():
 p=argparse.ArgumentParser();p.add_argument('--scene-stage',type=Path,required=True);p.add_argument('--scene-code',type=Path,required=True);p.add_argument('--repo',type=Path,required=True);p.add_argument('--blender',default='blender');a=p.parse_args()
 w=a.scene_stage.resolve(strict=True);src=a.scene_code.resolve(strict=True);here=Path(__file__).resolve().parent;j=w/'job';repo=a.repo.resolve(strict=True);d=w/'S05-donor-current';d.mkdir(exist_ok=False)
 if os.environ.get('GITHUB_ACTIONS')=='true':assert w.is_relative_to(Path(os.environ['RUNNER_TEMP']).resolve(strict=True))
 assert all((j/f).is_file() for f in ['native.blend','spec.json','inventory.json','surface-contacts.json'])
 for f in here.iterdir():
  if f.suffix in {'.json','.txt','.srt'} and f.name!='donor.json':shutil.copyfile(f,j/f.name)
 schema=read(j/'spec.json');files=set(schema['dependencies']);files.discard('dialogue-script-en.txt')
 for old in ('physical-evidence.json','geometry-evidence.json'):files.discard(old)
 for name in ('surface-contacts.json','gait-adjustments.json'):files.add(name)
 rt=dict(os.environ,SICK_DONOR_FOLDER=str(d),SICK_SCENE_CODE=str(src),SICK_DONOR_NATIVE=str(d/'native.blend'))
 for doc,codefile in [('actual-r14-film-retake.py','s05_finish_retake_15.py'),('front-table-legs.py','s05_finish_understructure.py'),('real-wrist-clearance.py','s05_finish_wrist_clearance.py'),('split-projection.py','s05_separate_surface_projection.py'),('gallery-gap-audit.py','verify_gallery_clearance.py'),('gallery-recess.py','recess_gallery.py'),('held_source_r13.py','hold_and_deflect_germ.py'),('projection_r13.py','s05_production_projection.py'),('source_geometry_r13.py','full_s05_geom_r13.py'),('authoring.py','stage.py'),('face-controls.py','face_controls.py'),('inventory-recipe.py','inventory.py'),('spaces.py','spaces.py'),('fix-r03.py','fix_r03.py'),('fix-dining.py','fix_dining.py'),('fix-swat.py','fix_swat.py'),('closed-architecture.py','close_architecture.py'),('check-surfaces.py','check_surface_contacts.py'),('packed-dependencies.py','pack_inputs.py')]:shutil.copyfile(src/codefile,j/doc);files.add(doc)
 # Snapshot from this run's temporary native source actors, not from final posed scene.
 (d/'donors').mkdir()
 for fp in (j/'donors').glob('*.blend'):shutil.copyfile(fp,d/'donors'/fp.name)
 shutil.copyfile(j/'source-clock.json',d/'source-clock.json')
 def call(tag,cmd):
  with (w/(tag+'.local-log')).open('wb') as show:rc=subprocess.run(list(map(str,cmd)),cwd=w,env=rt,stdout=show,stderr=subprocess.STDOUT).returncode
  if rc:raise RuntimeError('private SICK prep failed at '+tag)
 v1=repo/'production-v1-system/v1.py';assert sha(v1)=='684db5545c178356e17bc5ff816e7f5204aca3a7f57744adf71defadd19c0abb'
 call('neutral_staging',[a.blender,'-b','--disable-autoexec','-t','1',w/'SICK-stair-dining.blend','--python-exit-code','3','-P',here/'build_neutral.py'])
 for label,script in [('neutral_inventory','inventory.py'),('neutral_secure_deps','pack_inputs.py')]:call(label,[a.blender,'-b','--disable-autoexec','-t','1',d/'native.blend','--python-exit-code','4','-P',src/script])
 call('neutral_original_collector',[sys.executable,v1,'style-collect',d,d/'donor.json','--threads','1'])
 donor=read(d/'donor.json');expected=read(here/'donor.json')['actor_identities'];assert donor['actor_identities']==expected,'cold-run native actors differ from independently collected canonical original reference'
 shutil.copyfile(d/'donor.json',j/'donor.json');canon=read(j/'canonical-donors.json');canon['artifacts']={p.name:sha(p) for p in (j/'donors').glob('*.blend')};canon['donor_loaded']={'path':'donor.json','sha256':sha(j/'donor.json')};canon['method']='Independent unposed import of the same three temporary canonical actors; all eighteen identity hashes compared to approved donor-reference semantics, not recycled snapshot.';write(j/'canonical-donors.json',canon)
 c=read(j/'contract.json');c['project']['canonical_donor_evidence']={'path':'canonical-donors.json','sha256':sha(j/'canonical-donors.json')};c['donor_snapshot_sha256']=sha(j/'donor.json');write(j/'contract.json',c)
 # Enlist all checked source-only artifacts, not local logs, runtime snapshots or source audio/video.
 files.update(q.name for q in j.glob('*') if q.is_file() and q.suffix in {'.json','.txt','.srt','.py'} and q.name not in {'spec.json','native.json'});files|={'physical.json','native.json'}
 files -= {'spec.json',schema['source_clock'],schema['native_blend']};schema['dependencies']=sorted(files);write(j/'spec.json',schema)
 print('SICK/S05 canonical actor source snapshots verified; geometry and reviewer approvals are still required.')
if __name__=='__main__':main()
