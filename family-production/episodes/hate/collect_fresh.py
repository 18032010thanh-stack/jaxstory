"""Measure actual fresh rebuilt native state; emits no image, raw source or approval."""
import os,sys,json,hashlib,argparse,shutil,subprocess as sp
from pathlib import Path
def sh(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def jr(p):return json.loads(p.read_text())
def put(p,v):p.write_text(json.dumps(v,sort_keys=True,ensure_ascii=False,indent=2)+'\n')
def ref(p,t):return {'path':t,'sha256':sh(p/t)}
def main():
 a=argparse.ArgumentParser(description=__doc__)
 for k in ['repo','stage','redhead-receipt','dad-receipt']:a.add_argument('--'+k,required=True,type=Path)
 a.add_argument('--blender',default='blender');z=a.parse_args();os.umask(0o077)
 base=Path(__file__).resolve().parent;w=z.stage.resolve(strict=True);s=w/'S01';r=z.repo.resolve(strict=True);sys_py=r/'production-v1-system/v1.py';d=w/'donor'
 if os.environ.get('GITHUB_ACTIONS')=='true':
  if not w.is_relative_to(Path(os.environ['RUNNER_TEMP']).resolve(strict=True)):raise ValueError('all native intermediates must remain under RUNNER_TEMP')
 if (s/'physical.json').exists():raise ValueError('refuse to overwrite existing approval round')
 if d.exists():raise ValueError('new neutral donor capture required')
 (d/'deps').mkdir(parents=True,mode=0o700)
 for role in ['Dad','Redhead']:
  filename=f'Family-{role}-Actor-Only.blend';shutil.copyfile(s/'deps'/filename,d/'deps'/filename)
 shutil.copyfile(s/'source-clock.json',d/'source-clock.json')
 for t,name in [(z.redhead_receipt,'redhead-outfit-witness.json'),(z.dad_receipt,'dad-donor-evidence.json')]:shutil.copyfile(t,s/name)
 env={**os.environ,'FAMILY_EPISODE_WORK':str(w),'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1'}
 def run(args):sp.run(list(map(str,args)),check=True,env=env,cwd=w)
 run([z.blender,'--disable-autoexec','-b','-t','1','--python-exit-code','1','--python',base/'authoring/neutral_donor.py'])
 run([sys.executable,sys_py,'style-collect',d,d/'donor.json','--threads','2'])
 shutil.copyfile(d/'donor.json',s/'donor.json')
 ce={'source_pin':'80a4d152e7f34c38513b5b0d8279552b41dc468f','system_pin':'b4cb036572b96b840bb7bb04b553ddd0688717d7','neutral_observation':ref(s,'donor.json'),'fresh_rehydration_proofs':[ref(s,v)for v in ['dad-donor-evidence.json','redhead-outfit-witness.json']],'runtime_donors':[ref(s,'deps/Family-'+k+'-Actor-Only.blend')for k in ['Dad','Redhead']],'scope':'Actual neutral fresh state; independent visual and source inspection still needed.'}
 put(s/'canonical-donor-evidence.json',ce);ct=jr(base/'continuity/contract.template.json');ct['donor_snapshot_sha256']=sh(s/'donor.json');ct['project']['canonical_donor_evidence']=ref(s,'canonical-donor-evidence.json');ct['targets']['Redhead']['outfit_witness']=ref(s,'redhead-outfit-witness.json');put(s/'contract.json',ct)
 # No manually authored PASS is present. Art/manual evidence locked only after exact fresh capture, by real producer, QA, root.
 spec=jr(s/'spec.json');deps=set(spec['dependencies'])
 for t in ['assets.json','asset-rights-evidence.json','story.json','cinematic.json','dialogue-script-vi.txt','dad-hate-vi.srt','source-camera-evidence.json','source-roles-evidence.json','owner-language-approval.json','contract.json','canonical-donor-evidence.json','donor.json','redhead-outfit-witness.json','dad-donor-evidence.json','inventory.json','optical-measurements.json','type-and-faces.json','retinal-source-check.json','current-physics.json','packed-redhead-reopen.json','vi-timebound-cue-map.json','source-evidence-summary.json','glyph-outlines.json','deps/keyboard.glb','deps/screen.glb']:
  assert (s/t).is_file(),t;deps.add(t)
 spec['dependencies']=sorted(deps);put(s/'spec.json',spec)
 run([sys.executable,sys_py,'style-collect',s,s/'native.json','--threads','2']);n=jr(s/'native.json');d0=jr(s/'donor.json');l=n['actor_identities'];d1=d0['actor_identities']
 if l!=d1:raise ValueError('actual runtime protected identity values disagree')
 if n['native_sha256']!=sh(s/'native.blend') or len(n['frames'])!=191:raise ValueError('wrong snapshot coverage')
 dep=set(spec['dependencies']);dep.add('native.json');spec['dependencies']=sorted(dep);put(s/'spec.json',spec)
 put(w/'preflight-numeric.json',{'actual_native_sha256':sh(s/'native.blend'),'full_snapshot_sha256':sh(s/'native.json'),'donor_snapshot_sha256':sh(s/'donor.json'),'actor_ids':sorted(l),'cameras':len(n['cameras']),'frames':191,'gate':'Ready only for actual physical review. No picture/render approval.'})
if __name__=='__main__':main()
